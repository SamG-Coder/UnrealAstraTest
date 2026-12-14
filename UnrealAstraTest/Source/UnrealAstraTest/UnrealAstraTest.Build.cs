using UnrealBuildTool;
public class UnrealAstraTest : ModuleRules {
  public UnrealAstraTest(ReadOnlyTargetRules target) : base(target) {
    PCHUsage=PCHUsageMode.UseExplicitOrSharedPCHs;
    PublicDependencyModuleNames.AddRange(new string[]{"Core","CoreUObject","Engine","InputCore","MeshDescription","StaticMeshDescription","RenderCore","RHI"});
  }
}
