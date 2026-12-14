using UnrealBuildTool;
public class UnrealAstraTestTarget : TargetRules {
    public UnrealAstraTestTarget(TargetInfo target) : base(target){
        Type=TargetType.Game;
        DefaultBuildSettings=BuildSettingsVersion.V8;
        IncludeOrderVersion=EngineIncludeOrderVersion.Unreal5_9;
        ExtraModuleNames.Add("UnrealAstraTest");
    }
}
