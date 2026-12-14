#include "WorldMeshes.h"
#include "PrimitiveSceneProxy.h"
#include "Misc/SecureHash.h"
#include "Misc/PackageName.h"
#if WITH_EDITOR
#include "StaticMeshCompiler.h"
#include "UObject/SavePackage.h"
#endif

// Increment when editor build settings or vertex format change.
static const TCHAR* UnrealAstraTestVersion=TEXT("5.9-01");
#include "MeshDescription.h"
#include "StaticMeshAttributes.h"
#include "Engine/Texture2D.h"
#include "Misc/FileHelper.h"
#include "Materials/Material.h"
#include "Serialization/MemoryReader.h"

UMaterialInstanceDynamic* FUnrealAstraTestMeshes::MakeFinish(const FString& Label)
{
    if (auto* Found=Materials.Find(Label)) return *Found;
    FString Kind, Tex;
    Label.Split(TEXT("|"),&Kind,&Tex);
    UMaterial* Template=LoadObject<UMaterial>(nullptr,*FString::Printf(TEXT("/Game/Ridge/M_%s.M_%s"),*Kind,*Kind));
    checkf(Template, TEXT("Missing finish %s"), *Kind);
    auto* Result=UMaterialInstanceDynamic::Create(Template,Host);
    if (!Tex.IsEmpty())
    {
        auto* Map=LoadObject<UTexture2D>(nullptr,*FString::Printf(TEXT("/Game/Ridge/%s.%s"),*Tex,*Tex));
        checkf(Map,TEXT("Missing texture %s"),*Tex);
        Result->SetTextureParameterValue(TEXT("Art"),Map);
    }
    Materials.Add(Label,Result);
    return Result;
}

UStaticMesh* FUnrealAstraTestMeshes::Read(const FString& Name)
{
    if (auto* Found=Cache.Find(Name))return *Found;
    const FString Short=TEXT("SM_")+Name;
    const FString PackageName=TEXT("/Game/RidgeGeo/")+Short;
#if WITH_EDITOR
    TArray<uint8> Buffer;
    if(!FFileHelper::LoadFileToArray(Buffer,*(Base/(Name+TEXT(".rmesh")))))UE_LOG(LogTemp,Fatal,TEXT("No model %s"),*Name);
    const FString File=FPackageName::LongPackageNameToFilename(PackageName,FPackageName::GetAssetPackageExtension());
    const FString StampFile=Base/TEXT("Build")/(Name+TEXT(".key"));
    const FString Stamp=FString(UnrealAstraTestVersion)+TEXT(" ")+FMD5::HashBytes(Buffer.GetData(),Buffer.Num());
    FString Baked;
    if (FPaths::FileExists(File) && FFileHelper::LoadFileToString(Baked,*StampFile) && Baked==Stamp)
    {
        if (bBake) return nullptr;
        if (auto* Existing=LoadObject<UStaticMesh>(nullptr,*(PackageName+TEXT(".")+Short)))
        {
            Cache.Add(Name,Existing);
            ++Loaded;
            return Existing;
        }
        UE_LOG(LogTemp,Warning,TEXT("ASTRA could not load %s, using original geometry"),*Name);
    }
#else
    // Resolve cooked packages through IoStore. Only the transparent overlays and
    // unbaked meshes need source vertices in the packaged application.
    if (FPackageName::DoesPackageExist(PackageName))
    {
        UStaticMesh* Existing=LoadObject<UStaticMesh>(nullptr,*(PackageName+TEXT(".")+Short));
        if(!Existing) UE_LOG(LogTemp,Fatal,TEXT("Cannot load cooked model %s"),*Name);
        Cache.Add(Name,Existing);
        ++Loaded;
        return Existing;
    }
    TArray<uint8> Buffer;
    if(!FFileHelper::LoadFileToArray(Buffer,*(Base/(Name+TEXT(".rmesh")))))UE_LOG(LogTemp,Fatal,TEXT("Missing model %s"),*Name);
#endif
    FMemoryReader Stream(Buffer);
    uint32 Magic,Count;
    Stream << Magic << Count;
    if(Magic!=0x32474452 || !Count || Count>1024) UE_LOG(LogTemp,Fatal,TEXT("Invalid model %s"),*Name);
    UStaticMesh* Mesh=nullptr;
#if WITH_EDITOR
    UPackage* Package=nullptr;
    if (bBake)
    {
        Package=CreatePackage(*PackageName);
        Package->MarkAsFullyLoaded();
        Mesh=NewObject<UStaticMesh>(Package,*Short,RF_Public|RF_Standalone);
        Mesh->SetNumSourceModels(1);
        auto& Settings=Mesh->GetSourceModel(0).BuildSettings;
        Settings.bGenerateLightmapUVs=false;
        Settings.bRecomputeNormals=false;
        Settings.bRecomputeTangents=false;
        Settings.bRemoveDegenerates=true;
        Settings.bUseFullPrecisionUVs=true;
        Settings.bUseHighPrecisionTangentBasis=true;
        Settings.MaxLumenMeshCards=Name.StartsWith(TEXT("Route")) ? 20 : 32;
        auto& Detail=Mesh->GetNaniteSettings();
        Detail.bEnabled=true;
        Detail.bExplicitTangents=true;
        Detail.FallbackTarget=ENaniteFallbackTarget::RelativeError;
        Detail.FallbackRelativeError=Name==TEXT("GT") || Name==TEXT("Rim") ? 0.f : .35f;
    }
#endif
    if(!Mesh) Mesh=NewObject<UStaticMesh>(Host,NAME_None,RF_Transient);
    Mesh->GetStaticMaterials().Reset();
    FMeshDescription Desc;
    FStaticMeshAttributes Attr(Desc);
    Attr.Register();
    auto UVs=Attr.GetVertexInstanceUVs(); UVs.SetNumChannels(2);
    auto Positions=Attr.GetVertexPositions();
    auto Normals=Attr.GetVertexInstanceNormals();
    auto Tangents=Attr.GetVertexInstanceTangents();
    auto Signs=Attr.GetVertexInstanceBinormalSigns();
    auto Colors=Attr.GetVertexInstanceColors();
    auto Groups=Attr.GetPolygonGroupMaterialSlotNames();
    for (uint32 Section=0; Section<Count; ++Section)
    {
        ANSICHAR Key[65]={};
        Stream.Serialize(Key,64);
        uint32 NV=0,NT=0;
        Stream<<NV<<NT;
        if(NV>10000000 || NT>14000000 || Stream.TotalSize()-Stream.Tell()<int64(NV)*56+int64(NT)*12)
            UE_LOG(LogTemp,Fatal,TEXT("Invalid section %s"),*Name);
        const FString Label=ANSI_TO_TCHAR(Key);
        const FName Slot(*Label.Replace(TEXT("|"),TEXT("_at_")));
        FString Kind,Tex;
        Label.Split(TEXT("|"),&Kind,&Tex);
        UMaterial* Mat=LoadObject<UMaterial>(nullptr,*FString::Printf(TEXT("/Game/Ridge/M_%s.M_%s"),*Kind,*Kind));
        checkf(Mat,TEXT("Unknown material %s"),*Kind);
#if WITH_EDITOR
        if (bBake && IsTranslucentBlendMode(Mat->GetBlendMode()))
        {
            UE_LOG(LogTemp,Display,TEXT("ASTRA keep translucent %s on regular raster path"),*Name);
            Mesh->ClearFlags(RF_Public|RF_Standalone);
            ++Skipped;
            return nullptr;
        }
#endif
        Mesh->GetStaticMaterials().Add(FStaticMaterial(Mat,Slot));
        const FPolygonGroupID Group=Desc.CreatePolygonGroup();
        Groups[Group]=Slot;
        Desc.ReserveNewVertices(NV);
        Desc.ReserveNewVertexInstances(NV);
        Desc.ReserveNewTriangles(NT);
        TArray<FVertexInstanceID> Ids;
        Ids.Reserve(NV);
        for(uint32 I=0; I<NV; ++I)
        {
            float V[14];
            Stream.Serialize(V,sizeof(V));
            const auto Point=Desc.CreateVertex();
            const auto Id=Desc.CreateVertexInstance(Point);
            Ids.Add(Id);
            Positions[Point]=FVector3f(V[0],V[1],V[2])*100.f;
            FVector3f N=FVector3f(V[3],V[4],V[5]).GetSafeNormal();
            const FVector3f Ref=FMath::Abs(N.X)>.8 ? FVector3f(0,1,0) : FVector3f(1,0,0);
            Normals[Id]=N;
            Tangents[Id]=(Ref-N*FVector3f::DotProduct(Ref,N)).GetSafeNormal();
            Signs[Id]=1;
            UVs.Set(Id,0,FVector2f(V[6],V[7]));
            UVs.Set(Id,1,FVector2f(V[8],V[9]));
            Colors[Id]=FVector4f(V[10],V[11],V[12],V[13]);
        }
        for(uint32 I=0; I<NT; ++I)
        {
            uint32 T[3];
            Stream.Serialize(T,12);
            if(T[0]>=NV || T[1]>=NV || T[2]>=NV) UE_LOG(LogTemp,Fatal,TEXT("Bad index in %s"),*Name);
            const FVertexInstanceID Face[3]={Ids[T[0]],Ids[T[1]],Ids[T[2]]};
            Desc.CreateTriangle(Group,MakeArrayView(Face));
        }
    }
    UStaticMesh::FBuildMeshDescriptionsParams Build;
    Build.bCommitMeshDescription=bBake;
    Build.bFastBuild=!bBake;
    Build.bBuildSimpleCollision=false;
    Build.bMarkPackageDirty=false;
    if(!Mesh->BuildFromMeshDescriptions({&Desc},Build))UE_LOG(LogTemp,Fatal,TEXT("Build failed %s"),*Name);
#if WITH_EDITOR
    if(bBake)
    {
        FStaticMeshCompilingManager::Get().FinishCompilation({Mesh});
        if(!Mesh->HasValidNaniteData())UE_LOG(LogTemp,Fatal,TEXT("No Nanite data for %s"),*Name);
        FSavePackageArgs Args;
        Args.TopLevelFlags=RF_Public|RF_Standalone;
        if(!UPackage::SavePackage(Package,Mesh,*File,Args) ||
           !FFileHelper::SaveStringToFile(Stamp,*StampFile,FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM))
            UE_LOG(LogTemp,Fatal,TEXT("Failed saving %s"),*File);
        UE_LOG(LogTemp,Display,TEXT("ASTRA baked %s %d Nanite triangles"),*Name,Mesh->GetNumNaniteTriangles());
        ++Saved;
        Mesh->ClearFlags(RF_Standalone);
        return Mesh;
    }
#endif
    Cache.Add(Name,Mesh);
    return Mesh;
}
void FUnrealAstraTestMeshes::Apply(UStaticMeshComponent* C,const FString& Name)
{
    auto* Mesh=Read(Name);
    C->SetStaticMesh(Mesh);
    int32 Index=0;
    for (auto& Slot:Mesh->GetStaticMaterials())
        C->SetMaterial(Index++,MakeFinish(Slot.MaterialSlotName.ToString().Replace(TEXT("_at_"),TEXT("|"))));
}

void FUnrealAstraTestMeshes::Register(UStaticMeshComponent* C)
{
    C->RegisterComponent();
    ++ComponentCount;
#if WITH_EDITOR
    if(C->GetSceneProxy() && C->GetSceneProxy()->IsNaniteMesh())++NaniteComponents;
    else if(C->GetSceneProxy() && C->HasValidNaniteData())UE_LOG(LogTemp,Warning,TEXT("ASTRA fallback proxy for %s"),*C->GetStaticMesh()->GetName());
#endif
}

UStaticMeshComponent* FUnrealAstraTestMeshes::Moving(const FString& Name, bool bGlazed)
{
    auto* C=NewObject<UStaticMeshComponent>(Host);
    Apply(C,Name);
    C->SetMobility(EComponentMobility::Movable);
    C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    C->SetCanEverAffectNavigation(false);
    C->SetCastShadow(Name!=TEXT("Sky") && Name!=TEXT("Shade"));
    Host->AddInstanceComponent(C);
    Register(C);
    // Keep the transparent surfaces off the Nanite body and in its local frame.
    if (bGlazed)
    {
        auto* Glass=NewObject<UStaticMeshComponent>(Host);
        Glass->SetMobility(EComponentMobility::Movable);
        Glass->SetupAttachment(C);
        Glass->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Glass->SetCanEverAffectNavigation(false);
        Glass->SetCastShadow(false);
        Apply(Glass,Name+TEXT("_Glass"));
        Host->AddInstanceComponent(Glass);
        Register(Glass);
    }
    return C;
}
void FUnrealAstraTestMeshes::Assemble(AActor* Actor)
{
    Host=Actor;
    Base=FPaths::ProjectContentDir()/TEXT("Data");
    TArray<FString> Rows;
    FFileHelper::LoadFileToStringArray(Rows,*(Base/TEXT("Blocks.csv")));
    TMap<FString,TArray<FTransform>> Instances;
    for(auto& Row:Rows)
    {
        TArray<FString> F;
        if(Row.ParseIntoArray(F,TEXT(","))!=8)continue;
        auto Val=[&](int I){return FCString::Atod(*F[I]);};
        Instances.FindOrAdd(F[0]).Add(FTransform(FRotator(0,FMath::RadiansToDegrees(Val(4)),0), FVector(Val(1),Val(2),Val(3))*100.,FVector(Val(5),Val(6),Val(7))));
    }
    for(auto& Group:Instances)
    {
        auto* C=NewObject<UInstancedStaticMeshComponent>(Host);
        Apply(C,Group.Key);
        C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        C->SetCanEverAffectNavigation(false);
        C->SetCastShadow(!Group.Key.StartsWith(TEXT("Star")));
        C->SetMobility(EComponentMobility::Movable);
        if(Group.Key.StartsWith(TEXT("Grove"))) C->SetCullDistances(19600,28600);
        Host->AddInstanceComponent(C);
        C->AddInstances(Group.Value,false,false,false);
        Register(C);
    }
    UE_LOG(LogTemp,Display,TEXT("ASTRA %d static asset groups, %d placements"),Instances.Num(),Rows.Num());
}
