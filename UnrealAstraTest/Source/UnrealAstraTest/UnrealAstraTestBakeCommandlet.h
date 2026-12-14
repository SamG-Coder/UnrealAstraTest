#pragma once
#include "CoreMinimal.h"
#include "Commandlets/Commandlet.h"
#include "UnrealAstraTestBakeCommandlet.generated.h"

UCLASS()
class UUnrealAstraTestBakeCommandlet : public UCommandlet
{
    GENERATED_BODY()
public:
    UUnrealAstraTestBakeCommandlet();
    virtual int32 Main(const FString& Params) override;
};
