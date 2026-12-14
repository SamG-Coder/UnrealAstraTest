#include "UnrealAstraTestMode.h"
#include "WorldMeshes.h"
#include "RenderUtils.h"
#include "HAL/IConsoleManager.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/SceneCaptureComponentCube.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Engine/TextureRenderTargetCube.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "HAL/PlatformFileManager.h"
#include "Misc/FileHelper.h"
#include "Misc/CommandLine.h"
#include "Misc/App.h"
#include "UnrealClient.h"
#include "Components/AudioComponent.h"
#include "Sound/SoundWaveProcedural.h"
#include "InputKeyEventArgs.h"

#if defined(PLATFORM_WASM) && PLATFORM_WASM
static constexpr bool IsWebBuild=true;
#else
static constexpr bool IsWebBuild=false;
#endif

namespace Causeway {
struct Path {
    FVector P;
    double Heading,Half,Oncoming,WesternDrop,Branch,BranchDrop;
    FVector Forward() const {return {FMath::Cos(Heading), FMath::Sin(Heading),0};}
    FVector Right() const {return {-FMath::Sin(Heading), FMath::Cos(Heading),0};}
};
struct Lamp { FVector P; int Warm; };
struct Traffic {
    UStaticMeshComponent* Mesh;
    UStaticMeshComponent* Shade;
    double Start, Speed, Lane;
    bool Opposite;
    int Model;
    bool Exit;
    double Station=0,Velocity=0,Side=0;
    USpotLightComponent* Beam=nullptr;
};
static double Smooth(double X,double A,double B) {
    const double T=FMath::Clamp((X-A)/(B-A),0.,1.);
    return T*T*(3-2*T);
}
static double EaseSpeed(double X,double A,double B){
    if (X<A)return 0;
    return X>B ? X-(A+B)*.5 : .5*(X-A)*(X-A)/(B-A);
}
static double Distance(double T){
    return 32*T-15.2*EaseSpeed(T,28,35)+7.2*EaseSpeed(T,45,51);
}
static double Drift(double T) {
    return -3.57*Smooth(T,3.4,6.9)+3.56*Smooth(T,16.6,20.1)+.084*FMath::Sin(1.22*T);
}
}
struct FUnrealAstraTestScene
{
    using Path=Causeway::Path;
    using Lamp=Causeway::Lamp;
    using Traffic=Causeway::Traffic;
    AActor* Root=nullptr;
    APlayerController* PC=nullptr;
    FUnrealAstraTestMeshes Meshes;
    UStaticMeshComponent *Car=nullptr,*GroundShade=nullptr,*Sky=nullptr;
    UStaticMeshComponent* Wheels[4]{};
    USpotLightComponent* Beams[2]{};
    UPointLightComponent* Tail=nullptr;
    bool InputTest=false;
    USoundWaveProcedural* Stream=nullptr;
    UAudioComponent* Player=nullptr;
    TArray<uint8> Cruise, TrackMix;
    bool InMix=false;
    int32 Cursor=0;
    void Sound(float Dt) {
        if(Recording || !Player || !Stream)return;
        const bool Mix=Auto && Time<60 && TrackMix.Num()>0;
        const TArray<uint8>& Data=Mix?TrackMix:Cruise;
        if(Data.Num()<19200)return;
        Player->SetPaused(Paused);
        if(Paused)return;
        int32 Timeline=FMath::Clamp(int32(Time*48000),0,Data.Num()/4-1)*4;
        if(Mix!=InMix || (Mix && FMath::Abs(Cursor-Stream->GetAvailableAudioByteCount()-Timeline)>28800)){
            Stream->ResetAudio(); Cursor=Mix?Timeline:0;
            InMix=Mix;
        }
        if(Stream->GetAvailableAudioByteCount()<23040){
            if(!Mix && Cursor>=Data.Num())Cursor=0;
            int32 Size=FMath::Min(Data.Num()-Cursor,38400);
            if(Size>0){Stream->QueueAudio(Data.GetData()+Cursor,Size);Cursor+=Size;}
        }
        const double Motors=FMath::Clamp(.36+Speed*.024,.36,1.64);
        Player->SetPitchMultiplier(Mix?1.f:float(Motors));
        Player->SetVolumeMultiplier(Mix?.71f:float(.09+.63*FMath::Clamp(Speed/20.,0.,1.)));
        if(!Player->IsPlaying())Player->Play();
    }
    void BeginSound() {
        if(Recording || FParse::Param(FCommandLine::Get(),TEXT("NoSound")))return;
        if(!FFileHelper::LoadFileToArray(Cruise,*(Meshes.Base/TEXT("Cruise.pcm"))))return;
        FFileHelper::LoadFileToArray(TrackMix,*(Meshes.Base/TEXT("Drive.pcm")));
        Stream=NewObject<USoundWaveProcedural>(Root);
        Stream->SetSampleRate(48000);
        Stream->NumChannels=2;
        Stream->Duration=INDEFINITELY_LOOPING_DURATION;
        Player=Component<UAudioComponent>();
        Player->bAllowSpatialization=false;
        Player->SetSound(Stream);
        UE_LOG(LogTemp,Display,TEXT("ASTRA track %d manual %d"),TrackMix.Num(),Cruise.Num());
    }
    int Inspect=0;
    bool bStills=false;
    int32 StillIndex=0;
    static constexpr double Moments[]={2.38,17.68,30.12,33.75,45.22,53.0};
    static constexpr const TCHAR* Views[]={TEXT("01-Boulevard"),TEXT("02-Bridge"),TEXT("03-Fork"),TEXT("04-Terrace"),TEXT("05-Crossing"),TEXT("06-Downtown")};
    float Closest=10000.f;
    int Encounters=0;
    // Each light stays attached to its own emitter for the whole drive.
    struct Fixture { USpotLightComponent* Light; USpotLightComponent* Near; FVector P; float Power; };
    TArray<Fixture> Fixtures;
    TOptional<double> PassingLane;
    TArray<Lamp> Street;
    TArray<Path> Track;
    TArray<Traffic> Others;
    USceneCaptureComponentCube* Probe=nullptr;
    ACameraActor* Camera=nullptr;
    double Time=0, S=0, Offset=0, Speed=32, RelativeHeading=0, Steer=0, Roll=0, Spin=0, PrevSpeed=32;
    bool Auto=true,Brake=false,Recording=false,Paused=false,Debug=false;
    int32 Frames=0,FPS=60,Step=-1,Warmup=45,FrameNum=0,View=0;
    float Start=0,Stride=0,Fov=77.8f,Gain=-.44f,Height=1.984f,DistanceBack=6.57f;
    FString Output;
    TUniquePtr<IFileHandle> File;
    template<class T> T* Component(){
        T* C=NewObject<T>(Root);
        Root->AddInstanceComponent(C);
        C->SetMobility(EComponentMobility::Movable);
        C->RegisterComponent();
        return C;
    }
    Path At(double Station) const {
        double Q=FMath::Clamp(Station+144,0.,double(Track.Num()-1)-.000001);
        int I=int(Q);
        const Path& A=Track[I];const Path& B=Track[I+1];const double K=Q-I;
        return {FMath::Lerp(A.P,B.P,K), FMath::Lerp(A.Heading,B.Heading,K),FMath::Lerp(A.Half,B.Half,K),FMath::Lerp(A.Oncoming,B.Oncoming,K),FMath::Lerp(A.WesternDrop,B.WesternDrop,K),FMath::Lerp(A.Branch,B.Branch,K),FMath::Lerp(A.BranchDrop,B.BranchDrop,K)};
    }
    FTransform Along(double Station,double Y,double Heading=0) const {
        auto T=At(Station);
        const double Incline=FMath::Atan2(At(Station+1.25).P.Z-At(Station-1.25).P.Z,2.5);
        return FTransform(FRotator(FMath::RadiansToDegrees(Incline)*FMath::Cos(Heading), FMath::RadiansToDegrees(T.Heading+Heading),0), (T.P+Y*T.Right())*100.);
    }
    void ReadTrack(){
        TArray<FString> Rows;
        FFileHelper::LoadFileToStringArray(Rows,*(Meshes.Base/TEXT("Route.csv")));
        for(auto& Row:Rows){
            TArray<FString> F;
            if(Row.ParseIntoArray(F,TEXT(","))!=10)continue;
            auto V=[&](int I){return FCString::Atod(*F[I]);};
            Track.Add(Path{{V(1),V(2),V(3)},V(4),V(5),V(6),V(7),V(8),V(9)});
        }
        Rows.Reset();
        FFileHelper::LoadFileToStringArray(Rows,*(Meshes.Base/TEXT("Lamps.csv")));
        for(auto& Row:Rows){
            TArray<FString> F;
            if(Row.ParseIntoArray(F,TEXT(","))!=5)continue;
            auto V=[&](int I){return FCString::Atod(*F[I]);};
            Street.Add(Lamp{FVector(V(0),V(1),V(2))*100.,int(V(3))});
        }
        if (Track.Num()!=2195 || Street.Num()==0) UE_LOG(LogTemp,Fatal,TEXT("Inconsistent route or lighting data"));
    }
    USpotLightComponent* Spot(float Inner,float Outer,float Radius,float Power)
    {
        auto* C=Component<USpotLightComponent>();
        C->SetIntensityUnits(ELightUnits::Candelas);
        C->SetIntensity(Power);
        C->SetInnerConeAngle(Inner); C->SetOuterConeAngle(Outer);
        C->SetAttenuationRadius(Radius*100);
        C->SetSourceRadius(9);
        C->SetSoftSourceRadius(17);
        C->SetCastShadows(false);
        return C;
    }
#if PLATFORM_WINDOWS
    static int32 Setting(const TCHAR* Name)
    {
        const auto* Value=IConsoleManager::Get().FindConsoleVariable(Name);
        return Value ? Value->GetInt() : -1;
    }
    void RendererReport()
    {
        UE_LOG(LogTemp,Display,TEXT("ASTRA rendering: DXR=%d saved=%d/%d Nanite proxies=%d/%d recording=%d"),
            int(IsRayTracingEnabled()), Meshes.Loaded,Meshes.Cache.Num(),Meshes.NaniteComponents,Meshes.ComponentCount,int(Recording));
        for (const TCHAR* Name:{TEXT("r.DynamicGlobalIlluminationMethod"),TEXT("r.ReflectionMethod"),TEXT("r.Lumen.Supported"),
             TEXT("r.Lumen.DiffuseIndirect.Allow"),TEXT("r.Lumen.Reflections.Allow"),TEXT("r.Lumen.HardwareRayTracing"),
             TEXT("r.Lumen.HardwareRayTracing.LightingMode"),TEXT("r.Lumen.HardwareRayTracing.HitLighting.Allowed"),
             TEXT("r.Lumen.TranslucencyReflections.FrontLayer.Enable"),TEXT("r.AntiAliasingMethod"),TEXT("r.Nanite"),
             TEXT("r.Shadow.Virtual.Enable"),TEXT("r.VolumetricFog"),TEXT("r.ScreenPercentage")})
             UE_LOG(LogTemp,Display,TEXT("ASTRA %s=%d"),Name,Setting(Name));
    }
#else
    static int32 Setting(const TCHAR*) { return -1; }
#endif
    void Lighting()
    {
        for(int I=0;I<2;I++){
            auto* Sun=Component<UDirectionalLightComponent>();
            Sun->SetWorldRotation(FRotator(I?-22:-53,I?130:23,0));
            Sun->SetLightColor(I?FLinearColor(.68f,.78f,1):FLinearColor(.72f,.8f,1));
            Sun->SetIntensity(I?.19f:.29f);
            Sun->SetCastShadows(I==0);
        }
        auto* Mist=Component<UExponentialHeightFogComponent>();
        Mist->SetFogDensity(.0175f);
        Mist->SetVolumetricFog(!IsWebBuild);
        Mist->SetVolumetricFogDistance(14200.f);
        Mist->SetVolumetricFogScatteringDistribution(.21f);
        Mist->SetVolumetricFogExtinctionScale(.47f);
        Mist->SetFogHeightFalloff(.035f);
        Mist->SetStartDistance(1700);
        Mist->SetFogMaxOpacity(.86f);
        Mist->SetFogInscatteringColor(FLinearColor(.016f,.024f,.047f));
        for(const auto& Source:Street){
            auto* L=Spot(28,68,32,0);
            L->SetWorldLocationAndRotation(Source.P,FRotator(-89.6f,0,0));
            L->SetSourceRadius(34);
            L->SetSoftSourceRadius(52);
            L->SetLightColor(Source.Warm==1?FLinearColor(1.f,.493f,.198f):FLinearColor(.805f,.893f,1));
            L->SetVisibility(false);
            const float Watts=Source.Warm==3?1395.f:Source.Warm==1?648.f:Source.Warm==2?250.f:432.f;
            USpotLightComponent* Near=nullptr;
            if(!IsWebBuild && Source.Warm==0){
                Near=Spot(28,68,32,0);
                Near->SetWorldLocationAndRotation(Source.P,FRotator(-89.6f,0,0));
                Near->SetLightColor(FLinearColor(.805f,.893f,1));
                Near->SetSourceRadius(34);
                Near->SetSoftSourceRadius(52);
                Near->SetCastShadows(true);
                Near->SetVisibility(false);
            }
            Fixtures.Add(Fixture{L,Near,Source.P,Watts});
        }
        for (auto& L : Beams) {
            L=Spot(12,34,59,492);
            L->SetLightColor(FLinearColor(.79f,.885f,1.f));
            L->SetCastShadows(true);
            L->SetSourceRadius(7);
            L->SetSpecularScale(.035f);
        }
        for(auto& Bot:Others){
            Bot.Beam=Spot(11,32,42,0);
            Bot.Beam->SetLightColor(FLinearColor(.72f,.82f,1));
            Bot.Beam->SetSpecularScale(.34f);
            Bot.Beam->SetVisibility(false);
        }
        Tail=Component<UPointLightComponent>();
        Tail->SetIntensityUnits(ELightUnits::Candelas);
        Tail->SetAttenuationRadius(245);
        Tail->SetIntensity(.062f);
        Tail->SetCastShadows(false);
        Tail->SetSpecularScale(0);
        Tail->SetLightColor(FLinearColor(1,.001f,.004f));
        // Avoid rendering six extra scene views when Lumen owns the reflections.
        if(!IsWebBuild && Setting(TEXT("r.ReflectionMethod"))==1 && Setting(TEXT("r.Lumen.Reflections.Allow"))==1 &&
           Setting(TEXT("r.Lumen.Supported"))==1)
        {
            for(const auto& Item:Meshes.Materials)
                if(Item.Key.StartsWith(TEXT("Pane|")) || Item.Key.StartsWith(TEXT("Gloss|")))
                    Item.Value->SetScalarParameterValue(TEXT("Strength"),0.f);
            UE_LOG(LogTemp,Display,TEXT("ASTRA reflection probe bypassed"));
            return;
        }
        auto* RT=NewObject<UTextureRenderTargetCube>(Root);
        RT->ClearColor=FLinearColor(.018f,.022f,.032f);
        RT->Init(IsWebBuild?64:128,PF_FloatRGBA);
        RT->UpdateResourceImmediate(true);
        Probe=Component<USceneCaptureComponentCube>();
        Probe->bCaptureEveryFrame=false;
        Probe->bCaptureOnMovement=false;
        Probe->TextureTarget=RT;
        Probe->CaptureSource=SCS_SceneColorHDR;
        Probe->ShowFlags.SetDynamicShadows(false);
        Probe->ShowFlags.SetScreenSpaceReflections(false);
        Probe->ShowFlags.SetAmbientOcclusion(false);
        Probe->HideComponent(Car);
        Probe->HideComponent(GroundShade);
        for(auto* W:Wheels)Probe->HideComponent(W);
        Probe->ShowFlags.SetTranslucency(false);
        if(auto* Glass=Meshes.Materials.Find(TEXT("Pane|"))) (*Glass)->SetTextureParameterValue(TEXT("Live"),RT);
        Meshes.MakeFinish(TEXT("Gloss|"))->SetTextureParameterValue(TEXT("Live"),RT);
    }
    void UpdateLights(const FTransform& Body) {
        const FVector Eye=Camera->GetActorLocation();
        const double Far=IsWebBuild?18100.:35900.;
        for(auto& Fixture:Fixtures){
            auto* L=Fixture.Light;
            const double D2=FVector::DistSquared(Eye,Fixture.P);
            if(D2>=Far*Far){
                if(L->IsVisible())L->SetVisibility(false);
                if(Fixture.Near && Fixture.Near->IsVisible())Fixture.Near->SetVisibility(false);
                continue;
            }
            const double Fade=1.-Causeway::Smooth(FMath::Sqrt(D2),Far*.455,Far);
            const double NearWeight=Fixture.Near?1.-Causeway::Smooth(FMath::Sqrt(D2),2700.,5700.):0.;
            L->SetIntensity(float(Fixture.Power*Fade*(1.-NearWeight)));
            if(L->IsVisible()!=(NearWeight<1.))L->SetVisibility(NearWeight<1.);
            if(Fixture.Near){
                Fixture.Near->SetIntensity(float(Fixture.Power*NearWeight));
                if(Fixture.Near->IsVisible()!=(NearWeight>0.))Fixture.Near->SetVisibility(NearWeight>0.);
            }
        }
        for(int I=0;I<2;I++) {
            const float K=I?-1.f:1.f;
            auto* L=Beams[I];
            L->SetWorldLocationAndRotation(Body.TransformPosition(FVector(233,58*K,57)),Body.GetRotation()*FRotator(-3.3,4.7*K,0).Quaternion());
        }
        Tail->SetWorldLocation(Body.TransformPosition(FVector(-274,0,65)));
        Tail->SetIntensity(Brake?.14f:.051f);
        if(Probe && (FrameNum%(IsWebBuild?15:4)==0||Stride>.15)) {
            Probe->SetWorldLocation(Body.GetLocation()+FVector(0,0,144));
            Probe->CaptureScene();
        }
    }
    void Init(AActor* In)
    {
        Root=In;
        PC=In->GetWorld()->GetFirstPlayerController();
        PC->bAutoManageActiveCameraTarget=false;
        PC->bShowMouseCursor=false;

        const TCHAR* Cmd=FCommandLine::Get();
        FParse::Value(Cmd,TEXT("UnrealAstraTestCount="),Frames);
        FParse::Value(Cmd,TEXT("UnrealAstraTestFps="),FPS);
        FParse::Value(Cmd,TEXT("UnrealAstraTestStart="),Start);
        FParse::Value(Cmd,TEXT("UnrealAstraTestStride="),Stride);
        FParse::Value(Cmd,TEXT("UnrealAstraTestWarm="),Warmup);
        FParse::Value(Cmd,TEXT("UnrealAstraTestGain="),Gain);
        FParse::Value(Cmd,TEXT("UnrealAstraTestHeight="),Height);
        FParse::Value(Cmd,TEXT("UnrealAstraTestBack="),DistanceBack);
        FParse::Value(Cmd,TEXT("UnrealAstraTestFov="),Fov);
        FParse::Value(Cmd,TEXT("UnrealAstraTestView="),View);
        FParse::Value(Cmd,TEXT("UnrealAstraTestInspect="),Inspect);
        FParse::Value(Cmd,TEXT("UnrealAstraTestOut="),Output);
        FPS=FMath::Clamp(FPS,1,240); Step=-FMath::Max(3,Warmup);
        Recording=Frames>0 && !Output.IsEmpty();
        Auto=!FParse::Param(Cmd,TEXT("Drive"));
        Debug=FParse::Param(Cmd,TEXT("UnrealAstraTestDebug"));
        InputTest=FParse::Param(Cmd,TEXT("UnrealAstraTestTest"));
        bStills=FParse::Param(Cmd,TEXT("UnrealAstraTestStills"));
        if (bStills) Start=float(Moments[0]);
        const bool Review=bStills||FParse::Param(Cmd,TEXT("UnrealAstraTestReview"));
        if (InputTest||Review) Recording=false;
#if PLATFORM_WINDOWS
        if (Recording) {
            FApp::SetUseFixedTimeStep(true);
            FApp::SetFixedDeltaTime(1.0/FPS);
            UGameViewportClient::OnScreenshotCaptured().AddRaw(this,&FUnrealAstraTestScene::PixelsReady);
#if WITH_EDITOR
            FParse::Value(Cmd,TEXT("UnrealAstraTestEncoder="),Encoder);
#endif
            if(Encoder.IsEmpty())File.Reset(FPlatformFileManager::Get().GetPlatformFile().OpenWrite(*Output));
            if(!File && Encoder.IsEmpty())UE_LOG(LogTemp,Fatal,TEXT("Cannot open render destination"));
        }
#else
        Recording=false;
#endif
        Time=Start; S=Causeway::Distance(Time);
        Speed=Auto?32.:0.;
        if(Review){Paused=true;Auto=true;Seek(Start);}
        Meshes.Assemble(Root);
        ReadTrack();
        Car=Meshes.Moving(TEXT("GT"),true);
        GroundShade=Meshes.Moving(TEXT("Shade"));
        Sky=Meshes.Moving(TEXT("Sky"));
        for(auto& Wheel:Wheels) Wheel=Meshes.Moving(TEXT("Rim"));
        auto AddTraffic=[&](int N,double D,double V,double Y,bool Reverse=false,bool Exit=false){
            Others.Add(Traffic{Meshes.Moving(FString::Printf(TEXT("Traffic%d"),N),true),Meshes.Moving(TEXT("Shade")),D,V,Y,Reverse,N,Exit});
        };
        AddTraffic(3,0,0,0);
        AddTraffic(0,88,21.5,.08);
        AddTraffic(4,104,17.7,3.61);
        AddTraffic(6,137,18,3.63);
        AddTraffic(2,187,18.8,.13);
        AddTraffic(7,243,16,3.79);
        AddTraffic(8,353,17,-3.68);
        AddTraffic(1,46,17.6,3.77);
        AddTraffic(5,412,16,-3.61);
        AddTraffic(2,1178,8.12,-.2);
        AddTraffic(0,1470,3.98,.08);
        AddTraffic(6,1640,0,3.64);
        AddTraffic(1,1671,0,-3.65);
        AddTraffic(8,1755,0,0);
        AddTraffic(4,547,15.4,3.73,false,true);
        AddTraffic(6,679,15.4,3.73,false,true);
        for(int I=0; I<44; ++I) AddTraffic((I*7+1)%9,46+I*57,19+(I%3)*4,((I*5)%3-1)*3.65,true);
        ResetTraffic();
        Lighting();
        BeginSound();
        Camera=Root->GetWorld()->SpawnActor<ACameraActor>();
        auto* Cam=Camera->GetCameraComponent();
        Cam->SetConstraintAspectRatio(false);
        Cam->SetFieldOfView(Fov);
        FPostProcessSettings& Post=Cam->PostProcessSettings;
        Post.bOverride_LumenSceneLightingQuality=1;Post.LumenSceneLightingQuality=1.5f;
        Post.bOverride_LumenSceneDetail=1;Post.LumenSceneDetail=1.6f;
        Post.bOverride_LumenFinalGatherQuality=1;Post.LumenFinalGatherQuality=1.35f;
        Post.bOverride_LumenReflectionQuality=1;Post.LumenReflectionQuality=1.5f;
        Post.bOverride_LumenFrontLayerTranslucencyReflections=1;Post.LumenFrontLayerTranslucencyReflections=true;
        Post.bOverride_AutoExposureMethod=1; Post.AutoExposureMethod=AEM_Manual;
        Post.bOverride_AutoExposureApplyPhysicalCameraExposure=1;Post.AutoExposureApplyPhysicalCameraExposure=false;
        Post.bOverride_AutoExposureBias=1; Post.AutoExposureBias=Gain;
        Post.bOverride_BloomIntensity=1;Post.BloomIntensity=1.36f;
        Post.bOverride_BloomThreshold=1;Post.BloomThreshold=.26f;
        Post.bOverride_VignetteIntensity=1;Post.VignetteIntensity=.31f;
        Post.bOverride_MotionBlurAmount=1;Post.MotionBlurAmount=.26f;
        Post.bOverride_MotionBlurMax=1;Post.MotionBlurMax=3.0f;
        Post.bOverride_AmbientOcclusionIntensity=1; Post.AmbientOcclusionIntensity=1.12f;
        Post.bOverride_AmbientOcclusionRadius=1; Post.AmbientOcclusionRadius=85.f;
        Post.bOverride_SceneFringeIntensity=1;Post.SceneFringeIntensity=.18f;
        PC->SetViewTarget(Camera);
        UE_LOG(LogTemp,Display,TEXT("ASTRA live, %d lamps and %d cars. Replaying %.3f"),Street.Num(),Others.Num(),Time);
        Pose(0);
    }
    void Pose(float Dt){
        const auto PathNow=At(S);
        const FTransform Road=Along(S,Offset,RelativeHeading);
        FTransform Body=Road;
        const double Pitch=FMath::Clamp((Speed-PrevSpeed)*.23,-1.3,.62);
        const double Bob=.23*FMath::Sin(S*.63)+.16*FMath::Sin(S*.846);
        Body.AddToTranslation(FVector(0,0,Bob));
        Body.ConcatenateRotation(FRotator(Pitch,0,Roll).Quaternion());
        Car->SetWorldTransform(Body);
        FTransform Below=Road;Below.AddToTranslation(FVector(0,0,2.65));
        GroundShade->SetWorldTransform(Below);
        Sky->SetWorldLocation(Body.GetLocation());
        for(int I=0; I<4; ++I){
            const double Side=I%2==0?1.:-1.;
            const bool Front=I>=2;
            const FVector Hub(Front?134:-136,Side*(Front?84.7:85.9),35.5);
            FQuat Rotation=Road.GetRotation()*FRotator(0,(Front?Steer*21:0)+(Side>0?0:180),0).Quaternion()*FQuat(FVector::RightVector,Spin*Side);
            Wheels[I]->SetWorldLocationAndRotation(Road.TransformPosition(Hub),Rotation);
        }
        const double Turn=At(S+4).Heading-At(S-4).Heading;
        const double Setback=DistanceBack+FMath::Min(1.01,FMath::Abs(Turn)*9.)+.68*Causeway::Smooth(S,938,1075);
        FVector Travel=At(S-2).Forward();
        FRotator Look=Travel.Rotation();
        Look.Yaw+=FMath::RadiansToDegrees(.22*RelativeHeading+Turn*.41);
        Look.Pitch=Road.Rotator().Pitch*.74-3.65+.035*FMath::Cos(.76*S);
        Look.Roll=-Turn*6.4;
        auto Eye=Body.GetLocation()-Travel*(Setback*100)+FVector(0,0,Height*100-Road.GetUnitAxis(EAxis::X).Z*Setback*101);
        Eye+=PathNow.Right()*(FMath::Clamp(Turn*313.,-77.,77.)-.29*Steer*100.);
        if(View==1){
            Eye=Body.TransformPosition(FVector(90,0,125));
            Look=Body.Rotator();Look.Pitch-=2;
        }else if(View==2){
            Eye=Body.TransformPosition(FVector(613,154,166));
            Look=(Body.GetLocation()+FVector(0,0,72)-Eye).Rotation();
        }else if(View==3){
            Eye=Body.TransformPosition(FVector(-884,143,347));
            Look=(Body.TransformPosition(FVector(642,0,93))-Eye).Rotation();
        }
        if(Inspect) {
            int Shot=Inspect>0?Inspect:1+FMath::Max(0,Step);
            FVector Target;FVector Position;
            switch(Shot){
            case 1: Target={1328,-183,12};Position={1379,-152,13};break;
            case 2: Target={1328,-183,14};Position={1312,-91,21};break;
            case 3: Target={1419,-116,16};Position={1379,-133,12};break;
            case 4: Target={1419,-116,14};Position={1375,-97,20};break;
            case 5: Target={1301,36,13};Position={1232,22,14};break;
            case 6: Target={1440,-178,5};Position={1424,-202,4};break;
            case 7: Target={1110,5,24};Position={1025,-17,13};break;
            case 8: Target={1318,-100,12};Position={1331,-72,15};break;
            default: Target={1362,-110,12};Position={1357,-51,31};break;
            }
            Eye=Position*100.;
            Look=(Target-Position).Rotation();
            if(PC->PlayerCameraManager)PC->PlayerCameraManager->SetGameCameraCutThisFrame();
        }
        Camera->SetActorLocationAndRotation(Eye,Look);
        if(Stride>.15 && PC->PlayerCameraManager)PC->PlayerCameraManager->SetGameCameraCutThisFrame();
        UpdateLights(Body);
        for(auto& Bot:Others){
            const double D=Bot.Station,Side=Bot.Side;
            const bool Visible=(D>-96&&D<1960 && D-S>-68 && D-S<488 && (!Bot.Opposite||D<1196) && (!Bot.Exit||D<1170) && (Bot.Opposite||Bot.Exit||FMath::Abs(Side)<At(D).Half-1.04));
            if(Bot.Mesh->IsVisible()!=Visible){Bot.Mesh->SetVisibility(Visible,true);Bot.Shade->SetVisibility(Visible);}
            if(!Visible && Bot.Beam->IsVisible())Bot.Beam->SetVisibility(false);
            if(Visible){
                FTransform T=Along(D,Side);
                if(Bot.Opposite || Bot.Exit){
                    // Use two points on this carriageway to capture both its grade and yaw at a split.
                    auto Center=[&](double U) {
                        const auto P=At(U);
                        const double Y=Bot.Exit?P.Branch:Bot.Lane+P.Oncoming;
                        return (P.P+Y*P.Right()+FVector(0,0,Bot.Exit?P.BranchDrop:P.WesternDrop))*100.;
                    };
                    const double StepM=Bot.Exit?1.24:-1.24;
                    T=FTransform((Center(D+StepM)-Center(D-StepM)).Rotation(),Center(D));
                }
                Bot.Mesh->SetWorldTransform(T);
                const double Fade=1.-Causeway::Smooth(FMath::Abs(D-S),52.,D<S?67.:145.);
                if(Fade>0.){
                    Bot.Beam->SetWorldLocationAndRotation(T.TransformPosition(FVector(251,0,67)),T.GetRotation()*FRotator(-4.1,0,0).Quaternion());
                    Bot.Beam->SetIntensity(float(462.*Fade));
                    if(!Bot.Beam->IsVisible())Bot.Beam->SetVisibility(true);
                }else if(Bot.Beam->IsVisible())Bot.Beam->SetVisibility(false);
                if(Auto && Recording && Step>=0 && FMath::Abs(Side-Offset)<2.16){
                    Closest=FMath::Min(Closest,float(FMath::Abs(D-S)));
                    if (FMath::Abs(D-S)<6.)++Encounters;
                }
                T.AddToTranslation(FVector(0,0,2.81));
                Bot.Shade->SetWorldTransform(T);
            }
        }
    }
    static double Van(double T){
        return Causeway::Distance(T)+19.+.23*FMath::Square(FMath::Max(0.,35-T))+.035*FMath::Square(FMath::Max(0.,T-47));
    }
    double LeftBound(double X) const{
        // The temporary lane closure occupies the left shoulder and the taper.
        const double Work=Causeway::Smooth(X,42.,74.)*(1.-Causeway::Smooth(X,82.,105.));
        return FMath::Max(1.09-At(X).Half,-5.+3.78*Work);
    }
    bool OnRoute(const Traffic& T) const{
        return !T.Opposite && (T.Exit?T.Station<885.:FMath::Abs(T.Side)<At(T.Station).Half-1.04);
    }
    const Traffic* Leader(double X,double Y) const{
        const Traffic* Nearest=nullptr;
        for(const auto& C:Others){
            if(C.Station<=X || (Nearest && C.Station>=Nearest->Station) || FMath::Abs(C.Side-Y)>=2.24 || !OnRoute(C))continue;
            Nearest=&C;
        }
        return Nearest;
    }
    void PositionTraffic(Traffic& C,int Index) const{
        if(C.Opposite)C.Side=At(C.Station).Oncoming+C.Lane;
        else if(C.Exit)C.Side=At(C.Station).Branch;
        else if(!Index)C.Side=3.64*(1-Causeway::Smooth(Time,23,28))+.06*FMath::Cos(Time);
        else C.Side=C.Lane+.115*FMath::Sin(.44*Time+Index*4);
    }
    void ResetTraffic(){
        PassingLane.Reset();
        for(int I=0;I<Others.Num();++I){
            auto& C=Others[I];
            C.Velocity=!I?(Van(Time+.05)-Van(Time))*20.:(C.Opposite?-C.Speed:C.Speed);
            C.Station=!I?Van(Time):C.Start+C.Velocity*Time;
            PositionTraffic(C,I);
        }
    }
    void AdvanceTraffic(double Dt){
        // Read the previous positions for all vehicles before advancing any of them.
        for(int I=0;I<Others.Num();++I){
            auto& C=Others[I];
            if(C.Opposite)continue;
            double Desired=I?C.Speed:(Van(Time+.05)-Van(Time))*20.;
            if(OnRoute(C)){
                auto Follow=[&](double X,double Y,double V){
                    if(X>C.Station && FMath::Abs(Y-C.Side)<2.24)
                        Desired=FMath::Min(Desired,FMath::Max(0.,V+.75*(X-C.Station-7.-V*.5)));
                };
                Follow(S,Offset,Speed);
                if(const Traffic* Ahead=Leader(C.Station,C.Side))Follow(Ahead->Station,Ahead->Side,Ahead->Velocity);
            }
            C.Velocity=FMath::Clamp(Desired,FMath::Max(0.,C.Velocity-12.*Dt),C.Velocity+3.*Dt);
        }
        for(int I=0;I<Others.Num();++I){
            auto& C=Others[I]; C.Station+=C.Velocity*Dt;
            PositionTraffic(C,I);
        }
    }
    bool CanPass(double Y) const{
        if(FMath::Abs(Y-Offset)<2.9 || FMath::Abs(Y-Offset)>4.6)return false;
        for(double T : {0.,1.,2.,3.,4.}){
            double X=S+T*Speed;
            if(Y<LeftBound(X)||Y>At(X).Half-1.12)return false;
        }
        for(const auto& C:Others){
            if(!OnRoute(C)||FMath::Abs(C.Side-Y)>2.4)continue;
            const double Gap=C.Station-S,Future=Gap+3.6*(C.Velocity-Speed);
            if(FMath::Abs(Gap)<9. || FMath::Abs(Future)<12. || Gap*Future<=0.)return false;
        }
        return true;
    }
    void Guide(double Dt){
        double Destination=Causeway::Drift(Time);
        if(PassingLane.IsSet()){
            Destination=PassingLane.GetValue();
            if(FMath::Abs(Offset-Destination)<.06 && At(S+Speed*3).Half<4.9){
                PassingLane.Reset(); Destination=0.;
            }
        }
        if(const Traffic* Ahead=Leader(S,Offset)){
            const double Closing=Speed-Ahead->Velocity;
            if(Closing>.6 && Ahead->Station-S<14.+Closing*4.5 && FMath::Abs(Destination-Offset)<1.8){
                for(double Lane : {0.,-3.62,3.62}){
                    if(CanPass(Lane)){PassingLane=Lane;Destination=Lane;break;}
                }
            }
        }
        Destination=FMath::Clamp(Destination,LeftBound(S),At(S).Half-1.09);
        const double Dy=FMath::Clamp(Destination-Offset,-Dt*1.76,Dt*1.76);
        const double CruiseSpeed=(Causeway::Distance(Time+.1)-Causeway::Distance(Time))*10.;
        Speed=FMath::Clamp(CruiseSpeed,FMath::Max(0.,Speed-4.5*Dt),Speed+6.5*Dt);
        RelativeHeading+= (FMath::Atan(Dy/Dt/FMath::Max(5.,Speed))-RelativeHeading)*FMath::Min(1.,Dt*8.);
        Offset+=Dy;
        S+=Speed*Dt*FMath::Cos(RelativeHeading);
        Steer=FMath::Clamp(RelativeHeading*2.7+(At(S+3).Heading-At(S).Heading)*2,-1.,1.);
        Brake=Speed<PrevSpeed-.1*Dt;
    }
    void Seek(double Seconds)
    {
        Time=Seconds; S=Causeway::Distance(Time);
        Speed=PrevSpeed=100*(Causeway::Distance(Time+.01)-S);
        Offset=Causeway::Drift(Time);
        RelativeHeading=FMath::Atan((Causeway::Drift(Time+.04)-Causeway::Drift(Time-.04))/(.08*Speed));
        Brake=Time>28 && Time<35;
        Spin=S/.355;
        Steer=Roll=0.;
        ResetTraffic();
    }
#if PLATFORM_WINDOWS
    bool bCursorReleased=false;
    bool bPausedBeforeRelease=false;
    void SetCursorReleased(bool bRelease)
    {
        bCursorReleased=bRelease;
        PC->bShowMouseCursor=bRelease;
        if (bRelease)
        {
            bPausedBeforeRelease=Paused;
            Paused=true;
            FInputModeGameAndUI Mode;
            Mode.SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock);
            Mode.SetHideCursorDuringCapture(false);
            PC->SetInputMode(Mode);
        }
        else
        {
            Paused=bPausedBeforeRelease;
            PC->SetInputMode(FInputModeGameOnly());
        }
    }
#endif
    void Drive(float Dt)
    {
        if(!Recording){
#if PLATFORM_WINDOWS
            // Keep the native title bar usable. Do not advance the car while
            // the driver is moving or resizing the window.
            if(PC->WasInputKeyJustPressed(EKeys::Escape))
            {
                SetCursorReleased(!bCursorReleased);
                return;
            }
            if(bCursorReleased)
            {
                if (PC->WasInputKeyJustPressed(EKeys::LeftMouseButton))
                    SetCursorReleased(false);
                return;
            }
#endif
            if(PC->WasInputKeyJustPressed(EKeys::C)){View=(View+1)%4;Pose(0);}
            const FKey Checkpoints[]={EKeys::One,EKeys::Two,EKeys::Three,EKeys::Four,EKeys::Five,EKeys::Six};
            for(int i=0;i<6;i++)if(PC->WasInputKeyJustPressed(Checkpoints[i])){
                Auto=true; Seek(Moments[i]);
                if (PC->PlayerCameraManager)PC->PlayerCameraManager->SetGameCameraCutThisFrame();
                Pose(0);
            }
            if(PC->WasInputKeyJustPressed(EKeys::R)){Seek(0);if(!Auto)Speed=PrevSpeed=0.;Pose(0);}
            if(PC->WasInputKeyJustPressed(EKeys::P))Paused=!Paused;
            if(PC->WasInputKeyJustPressed(EKeys::Tab)){Auto=!Auto;PassingLane.Reset();}

        }
        auto Down=[&](FKey K){return PC->IsInputKeyDown(K);};
        double Throttle=(Down(EKeys::W)||Down(EKeys::Up))?1:PC->GetInputAnalogKeyState(EKeys::Gamepad_RightTriggerAxis);
        double Stop=(Down(EKeys::S)||Down(EKeys::Down))?1:PC->GetInputAnalogKeyState(EKeys::Gamepad_LeftTriggerAxis);
        double X=double(Down(EKeys::D)||Down(EKeys::Right))-double(Down(EKeys::A)||Down(EKeys::Left));
        if(X==0 && FMath::Abs(PC->GetInputAnalogKeyState(EKeys::Gamepad_LeftX))>.11) X=PC->GetInputAnalogKeyState(EKeys::Gamepad_LeftX);
        if(!Recording && (X!=0||Throttle>.18||Stop>.18||Down(EKeys::SpaceBar))) Auto=false;
        if(Paused&&!Recording)return;
        const double PreviousTime=Time;
        if(Recording) Time=Start+FMath::Max(0,Step)*(Stride>.001?double(Stride):1./FPS);
        else Time+=Dt;
        PrevSpeed=Speed;
        const double Elapsed=Time-PreviousTime;
        if(Recording && (Elapsed>.1 || Elapsed<=0.)){
            Seek(Time);
            Pose(0);
            return;
        }
        if(Elapsed<=0)return;
        AdvanceTraffic(Elapsed);
        const double Before=S;
        const double OldSide=Offset;
        if(Auto){
            Guide(Elapsed);
        }else{
            PassingLane.Reset();
            double Old=S;
            Brake=Stop>.05||Down(EKeys::SpaceBar);
            const double Drag=.46+.0023*Speed*Speed;
            Speed=FMath::Clamp(Speed+Dt*(Throttle*8.45-Stop*13.4-(Down(EKeys::SpaceBar)?16.2:0)-Drag-9.8*Along(S,0).GetUnitAxis(EAxis::X).Z),0.,66.);
            Steer=FMath::FInterpTo(Steer,X,Dt,X==0?12.:7.2);
            S+=Dt*Speed*FMath::Cos(RelativeHeading);
            double WheelAngle=Steer*.435/(1+.0036*Speed*Speed);
            RelativeHeading+=Speed*Dt/2.7*FMath::Tan(WheelAngle)-(At(S).Heading-At(Old).Heading);
            RelativeHeading*=FMath::Exp(-Dt*(X==0?4.6:1.36));
            RelativeHeading=FMath::Clamp(RelativeHeading,-.62,.62);
            Offset+=Dt*Speed*FMath::Sin(RelativeHeading);
            double Limit=At(S).Half-1.09;
            if(FMath::Abs(Offset)>Limit){
                Offset=FMath::Clamp(Offset,-Limit,Limit);
                Speed*=1-FMath::Abs(RelativeHeading)*.54;
                RelativeHeading*= -.15;
            }
        }
        if(const Traffic* Lead=Leader(Before,Offset)){
            const double Gap=Lead->Station-Before;
            const double Safe=FMath::Sqrt(FMath::Square(Lead->Velocity)+18.*FMath::Max(0.,Gap-7.-.39*Lead->Velocity));
            const double Bound=FMath::Max(0.,(Gap-5.75)/Elapsed);
            const double Limited=FMath::Min(Bound,FMath::Max(Safe,Speed-13.*Elapsed));
            if(Speed>Limited){
                Speed=Limited; Brake=true;
                S=FMath::Min(S,Before+Speed*Elapsed);
            }
        }
        for(const auto& CarAhead:Others){
            if(OnRoute(CarAhead) && FMath::Abs(CarAhead.Station-S)<5.85 &&
               FMath::Abs(CarAhead.Side-Offset)<2.24 && FMath::Abs(CarAhead.Side-Offset)<FMath::Abs(CarAhead.Side-OldSide)){
                Offset=OldSide; RelativeHeading=0.; break;
            }
        }
        Offset=FMath::Clamp(Offset,LeftBound(S),At(S).Half-1.09);
        Spin+=(S-Before)/.355;
        Roll=FMath::FInterpTo(Roll,Steer*1.36,Dt,6.);
        if(S>1830){Seek(0.);if(!Auto)Speed=PrevSpeed=0.;}
        Pose(Dt);
    }
#if PLATFORM_WINDOWS
    FProcHandle Video;
    void* EncoderIn=nullptr;
    FString Encoder;
    bool SendToVideo(int W,int H,const TArray<FColor>& P){
#if WITH_EDITOR
        if (EncoderIn==nullptr){
            void* ReadPipe=nullptr;
            if(!FPlatformProcess::CreatePipe(ReadPipe,EncoderIn,true))return false;
            FString Soundtrack=FPaths::ConvertRelativePathToFull(FPaths::ProjectDir()/TEXT("Art/Drive.wav"));
            FString Args=FString::Printf(TEXT("-nostdin -hide_banner -loglevel error -y -f rawvideo -pix_fmt bgra -video_size %dx%d -framerate %d -i pipe:0 -ss %.6f -i \"%s\" -map 0:v:0 -map 1:a:0 -c:v h264_nvenc -preset p6 -rc vbr -cq 15 -b:v 60M -maxrate 100M -bufsize 144M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=in_range=full:out_range=tv:out_color_matrix=bt709 -c:a aac -b:a 256k -movflags +faststart -shortest \"%s\""), W,H,FPS,Start,*Soundtrack,*Output);
            Video=FPlatformProcess::CreateProc(*Encoder,*Args,false,true,true,nullptr,0,nullptr,nullptr,ReadPipe);
            FPlatformProcess::ClosePipe(ReadPipe,nullptr);
            if(!Video.IsValid())return false;
        }
        const uint8* Bytes=reinterpret_cast<const uint8*>(P.GetData());
        int Left=P.Num()*4;
        while(Left>0){
            int32 Count=0;
            if(!FPlatformProcess::WritePipe(EncoderIn,Bytes,Left,&Count)||Count<=0)return false;
            Bytes+=Count;Left-=Count;
        }
        return true;
#else
        return false;
#endif
    }
    void FinishVideo(){
        if(EncoderIn){
            FPlatformProcess::ClosePipe(nullptr,EncoderIn); EncoderIn=nullptr;
        }
        if(Video.IsValid()){
            FPlatformProcess::WaitForProc(Video);
            int32 Result=-1;
            FPlatformProcess::GetProcReturnCode(Video,&Result);
            UE_LOG(LogTemp,Display,TEXT("ASTRA encoder exit %d"),Result);
            FPlatformProcess::CloseProc(Video);
        }
    }
    int Written=0;
    void PixelsReady(int32 W,int32 H,const TArray<FColor>& P){
        if(Written>=Frames) return;
        if(P.Num()!=W*H||!(File?File->Write(reinterpret_cast<const uint8*>(P.GetData()),P.Num()*4LL):SendToVideo(W,H,P))){
            UE_LOG(LogTemp,Error,TEXT("ASTRA failed recording frame %d"),Written);
            FPlatformMisc::RequestExit(false);return;
        }
        ++Written;
        if(Written%120==0||Written==1||Written==Frames) UE_LOG(LogTemp,Display,TEXT("ASTRA frame %d of %d at %dx%d t=%.2f s=%.2f"),Written,Frames,W,H,Time,S);
        if(Written==Frames){
            UE_LOG(LogTemp,Display,TEXT("ASTRA lane check nearest %.3fm overlap frames %d"),Closest,Encounters);
            File.Reset(); FinishVideo(); FPlatformMisc::RequestExit(false);
        }
    }
    ~FUnrealAstraTestScene(){FinishVideo();if(Recording)UGameViewportClient::OnScreenshotCaptured().RemoveAll(this);}
#endif
    void Advance(float Dt){
#if PLATFORM_WINDOWS
        if(Recording && Step>=Frames){if(FrameNum++>Warmup+Frames+95)FPlatformMisc::RequestExit(false);return;}
#endif
        if(FrameNum==2 && PC->PlayerInput){PC->SetInputMode(FInputModeGameOnly());}
        if(!Recording&&FrameNum<5){Pose(0);FrameNum++;return;}
#if PLATFORM_WINDOWS
        if(InputTest && Step>=0) {
            auto Key=[&](FKey K,bool On){ PC->InputKey(FInputKeyEventArgs(PC->GetWorld()->GetGameViewport()->Viewport,FInputDeviceId::CreateFromInternalId(0),K,On?IE_Pressed:IE_Released,On?1.f:0.f,false,FPlatformTime::Cycles64())); };
            if(Step==0)Key(EKeys::W,true);
            if(Step==46)Key(EKeys::D,true);
            if(Step==79){Key(EKeys::D,false);Key(EKeys::A,true);}
            if(Step==115){Key(EKeys::A,false);Key(EKeys::W,false);Key(EKeys::SpaceBar,true);}
        }
        if(bStills)
        {
            // Independent stationary camera positions, letting lighting and TSR settle.
            if(FrameNum==20)RendererReport();
            if(FrameNum>0 && FrameNum%72==0)
            {
                const FString Dir=FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/TEXT("Screenshots/UnrealAstraTestReview"));
                IFileManager::Get().MakeDirectory(*Dir,true);
                const FString Image=Dir/(FString(Views[StillIndex])+TEXT(".png"));
                FScreenshotRequest::RequestScreenshot(Image,false,false);
                UE_LOG(LogTemp,Display,TEXT("ASTRA still %.2f %s"),Time,*Image);
            }
            if(FrameNum>72 && FrameNum%72==7){
                if(++StillIndex>=UE_ARRAY_COUNT(Moments)){bStills=false;FPlatformMisc::RequestExit(false);return;}
                Seek(Moments[StillIndex]);Pose(0);
                if (PC->PlayerCameraManager)PC->PlayerCameraManager->SetGameCameraCutThisFrame();
            }
            ++FrameNum;
            return;
        }
#endif
        Drive(Recording?1.f/FPS:FMath::Min(.065f,Dt));
        Sound(Dt);
#if PLATFORM_WINDOWS
        if (FrameNum==30) RendererReport();
        // Unreal prints GPU event timings to the log only. No frame readback.
        if (InputTest && !Recording && Step==103 && FParse::Param(FCommandLine::Get(),TEXT("UnrealAstraTestStats")))
        {
            PC->ConsoleCommand(TEXT("r.ProfileGPU.ShowUI 0"));
            PC->ConsoleCommand(TEXT("r.ProfileGPU.ThresholdPercent 0"));
            PC->ConsoleCommand(TEXT("ProfileGPU"));
        }
        if (InputTest && !Recording && Step==165)FPlatformMisc::RequestExit(false);
        if(Debug && FrameNum%15==0)UE_LOG(LogTemp,Display,TEXT("ASTRA telemetry time %.4f station %.3f lateral %.3f speed %.3f steer %.3f mode %d"),Time,S,Offset,Speed,Steer,int(Auto));
        if(Recording && Step>=0)FScreenshotRequest::RequestScreenshot(false);
#endif
        ++Step;++FrameNum;
    }
};
AUnrealAstraTestMode::AUnrealAstraTestMode(){PrimaryActorTick.bCanEverTick=true;PrimaryActorTick.bStartWithTickEnabled=true;DefaultPawnClass=nullptr;}
void AUnrealAstraTestMode::BeginPlay(){
    Super::BeginPlay();
    Scene=MakeShared<FUnrealAstraTestScene>();
    Scene->Init(GetWorld()->SpawnActor<AActor>());
}
void AUnrealAstraTestMode::Tick(float Dt){Super::Tick(Dt);if(Scene) Scene->Advance(Dt);}
void AUnrealAstraTestMode::EndPlay(const EEndPlayReason::Type R){Scene.Reset();Super::EndPlay(R);}
