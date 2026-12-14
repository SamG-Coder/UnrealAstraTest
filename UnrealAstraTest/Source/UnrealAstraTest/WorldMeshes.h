#pragma once
#include "CoreMinimal.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
struct FUnrealAstraTestMeshes
{
    AActor* Host = nullptr;
    TMap<FString,UStaticMesh*> Cache;
    TMap<FString,UMaterialInstanceDynamic*> Materials;
    FString Base;
    bool bBake = false;
    int32 Skipped=0, Saved=0, Loaded=0, NaniteComponents=0, ComponentCount=0;
    void Apply(UStaticMeshComponent* Component, const FString& Name);
    void Register(UStaticMeshComponent* Component);
    UMaterialInstanceDynamic* MakeFinish(const FString& Label);
    UStaticMesh* Read(const FString& Name);
    UStaticMeshComponent* Moving(const FString& Name, bool bGlazed=false);
    void Assemble(AActor* Actor);
};
