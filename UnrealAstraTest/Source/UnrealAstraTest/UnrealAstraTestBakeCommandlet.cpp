#include "UnrealAstraTestBakeCommandlet.h"
#include "WorldMeshes.h"
#include "Misc/FileHelper.h"

UUnrealAstraTestBakeCommandlet::UUnrealAstraTestBakeCommandlet()
{
    IsClient=false;
    IsServer=false;
    IsEditor=true;
    LogToConsole=true;
}
int32 UUnrealAstraTestBakeCommandlet::Main(const FString& Params)
{
#if WITH_EDITOR
    FUnrealAstraTestMeshes Scene;
    Scene.Base=FPaths::ProjectContentDir()/TEXT("Data");
    Scene.bBake=true;
    IFileManager::Get().MakeDirectory(*(Scene.Base/TEXT("Build")),true);
    IFileManager::Get().MakeDirectory(*(FPaths::ProjectContentDir()/TEXT("UnrealAstraTestGeo")),true);
    FString Only;
    FParse::Value(*Params,TEXT("UnrealAstraTestOnly="),Only);
    TArray<FString> Rows;
    if(!FFileHelper::LoadFileToStringArray(Rows,*(Scene.Base/TEXT("Blocks.csv")))) return 2;
    TSet<FString> List;
    for(const auto& Row:Rows)
    {
        FString Model,Rest;
        if(!Row.Split(TEXT(","),&Model,&Rest))continue;
        List.Add(Model);
    }
    List.Add(TEXT("GT")); List.Add(TEXT("Rim"));
    for(int I=0;I<9;++I) List.Add(FString::Printf(TEXT("Traffic%d"),I));
    if(!Only.IsEmpty() && !List.Contains(Only))return 3;
    for(const FString& Model:List)
    {
        if(!Only.IsEmpty() && Only!=Model)continue;
        if(Scene.Read(Model) && (Scene.Saved%5==0 || Model.StartsWith(TEXT("Traffic"))))
            CollectGarbage(RF_NoFlags);
    }
    UE_LOG(LogTemp,Display,TEXT("ASTRA bake complete, %d built, %d eligible"),Scene.Saved,Only.IsEmpty()?List.Num()-Scene.Skipped:1-Scene.Skipped);
    return 0;
#else
    return 1;
#endif
}
