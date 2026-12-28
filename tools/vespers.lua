-- Editable Lighting overrides only. Preserve unrelated passes and overrides.
local r,p=kaiju.render,kaiju.params()
local function grade(platform)
    local t={
        maxAnisotropy=platform and 8 or 4,
        shadows={enabled=true,near=35,distance=218,memoryMiB=96,blend=.158,cache=true,stable=true,detail=.82,
                 overrideSun=true,azimuth=43,elevation=23,contact=platform and 0 or .14},
        atmosphere={enabled=true,stageSun=true,air=.91,haze=1.12,strength=.88,
                    fogDensity=.0052,fogHeight=-1.1,fogFalloff=.066,fogStart=4,
                    fogColor={.382,.475,.588},shafts=.21,samples=8},
        skylight={color={.484,.72,1},intensity=.79,strength=.94,indoor=.238,outdoor=1,
                  distance=21,transmission=.64,screenRadius=.92,screenStrength=.93},
        reflections={intensity=.87,normalFilter=.68,foliage=.63},
        post={enabled=true,autoExposure=false,toneMap='aces',exposure=1.03,bloom=.16,
              threshold=1.18,contrast=1.036,saturation=1.026,tint={1,.994,1},vignette=.136},
    }
    if platform then
        t.platform=platform
        t.rayTracing={giStrength=.33,aoStrength=.53,contactDistance=.91,maxRoughness=.56,reflectionStrength=.21}
    end
    r.configure(t)
end
grade(nil)
grade('windows')
local effective=r.settings().effective
if p.save then r.save{} end
return effective


