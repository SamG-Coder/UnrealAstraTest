#pragma once
#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "UnrealAstraTestMode.generated.h"
struct FUnrealAstraTestScene;
UCLASS()
class AUnrealAstraTestMode : public AGameModeBase
{
    GENERATED_BODY()
    TSharedPtr<FUnrealAstraTestScene> Scene;
public:
    AUnrealAstraTestMode();
    virtual void BeginPlay() override;
    virtual void Tick(float Dt) override;
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;
};
