"""Download the CC0 models and textures the scene uses from Poly Haven.  python3 fetch.py <folder>"""
import sys,os,json,urllib.request as U
from concurrent.futures import ThreadPoolExecutor as T
OUT=sys.argv[1];UA={"User-Agent":"scene-fetch/1.0"}
MODELS="""exterior_aircon_unit modular_industrial_pipes_01 modular_airduct_rectangular_01 modular_electric_cables utility_box_01 utility_box_02 power_box_01
lifebuoy flood_lights metal_tool_chest tool_cart pachira_aquatica_01 potted_plant_01 potted_plant_04 calathea_orbifolia_01 fern_02 shrub_03 planter_box_01
plastic_crate_01 plastic_crate_02 plastic_crate_03 security_camera_01 propane_tank portable_generator plastic_monobloc_chair_01 metal_stool_01 wooden_crate_02
hanging_industrial_lamp caged_hanging_light steel_frame_shelves_01 overhead_crane industrial_storage_cart modular_fire_escape modular_urban_apartments_facade
modular_factory_facade rollershutter_door island_tree_01 ocean_buoy barrel_03 hand_truck metal_jerrycan trashbag industrial_pastic_container old_military_compressor
drawer_cabinet wooden_stool_01 cardboard_box_01 mounted_fluorescent_lights industrial_wall_lamp
bananas wicker_basket_01 wicker_basket_02 food_lime_01 food_pomegranate_01 food_avocado_01 lemon wooden_crate_01 pot_enamel_01 brass_pot_01 metal_stool_02
wooden_display_shelves_01 wooden_bowl_01 drill_press_01 metal_toolbox ladder_sectioned_01 portable_welding_cart steel_frame_shelves_02 worn_metal_rack
metal_office_desk desk_lamp_arm_01 plastic_container small_lpg_tank""".split()
TEX={"concrete_floor_worn_001":"4k","asphalt_02":"4k","hangar_concrete_floor":"4k","rough_concrete":"2k","concrete_wall_008":"2k","metal_plate":"2k","rusty_metal_02":"2k","corrugated_iron_02":"2k","green_metal_rust":"2k","cobblestone_embedded_asphalt":"4k","painted_metal_shutter":"2k"}
def j(a):return json.load(U.urlopen(U.Request("https://api.polyhaven.com/files/"+a,headers=UA),timeout=60))
def get(u,p):
    if os.path.exists(p):return
    os.makedirs(os.path.dirname(p),exist_ok=True)
    for _ in range(3):
        try:
            b=U.urlopen(U.Request(u,headers=UA),timeout=120).read();open(p,"wb").write(b);return
        except Exception as e:err=e
    print("failed",u,err)
def model(m):
    try:f=j(m)["blend"]["1k"]["blend"]
    except Exception as e:print("no model",m,e);return []
    d=f"{OUT}/models/{m}";return [(f["url"],f"{d}/{m}.blend")]+[(v["url"],f"{d}/{k}") for k,v in f.get("include",{}).items()]
def tex(t):
    f=j(t[0]);r=[]
    for k,n in(("Diffuse","diff"),("Rough","rough"),("nor_gl","nor"),("Displacement","disp")):
        if k in f and t[1] in f[k]:r.append((f[k][t[1]]["jpg"]["url"],f"{OUT}/tex/{t[0]}_{n}.jpg"))
    return r
with T(12) as p:
    jobs=[x for l in list(p.map(model,MODELS))+list(p.map(tex,TEX.items())) for x in l];print(len(jobs),"files");list(p.map(lambda a:get(*a),jobs))
