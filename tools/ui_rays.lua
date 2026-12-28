-- First install after configuring the project's base daylight profile.
local render = kaiju.render
render.configure{platform="windows", maxAnisotropy=8, giTargetFPS=60,
    rayTracing={quality="advanced", enabled=true, backend="auto",
      globalIllumination=true,giQuality="high",giDistance=5.5,giStrength=.36,
      ambientOcclusion=true,aoRadius=.44,aoStrength=.58,contactShadows=true,
      contactDistance=1.25, directionalShadows=false,localShadows=false,
      reflections=true,reflectionDistance=12,reflectionStrength=.48,maxRoughness=.42,
      maxDistance=40,historyWeight=.85,denoise=true,animated=true,foliage=false}}
local r = render.settings{platform="windows"}.config.overrides["@windows"].rayTracing
assert(r.enabled and r.globalIllumination and r.reflections and r.contactShadows)
if kaiju.params().save then render.save{} end
return r
