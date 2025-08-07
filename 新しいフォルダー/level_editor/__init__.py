
bl_info = {
    "name": "レベルエディタ",
    "author": "Taro Kamata",
    "version": (1, 0),
    "blender": (4, 1, 0),
    "location": "",
    "description": "レベルエディタ",
    "warning": "",
    "support": "COMMUNITY",
    "wiki_url": "",
    "tracker_url": "",
    "category": "Object"
}

import bpy
from .stretch_vertex import MYADDON_OT_stretch_vertex
from .export_scene import MYADDON_OT_export_scene
from .menu import TOPBAR_MT_my_menu
from .operator_ico import MYADDON_OT_create_ico_sphere
from .custom_property import (
    MYADDON_OT_add_filename,
    MYADDON_OT_add_collider,
    OBJECT_PT_file_name,
    OBJECT_PT_collider
)
from .draw_collider import DrawCollider
from .disabled import (
    MYADDON_OT_add_disabled_flag,
    OBJECT_PT_add_disabled_flag
)
from .spawn import(
    MYADDON_OT_spawn_import_symbol,
    MYADDON_OT_spawn_create_symbol,
    MYADDON_OT_spawn_create_player_symbol,
    MYADDON_OT_spawn_create_enemy_symbol
) 

# メニュー項目の描画
def draw_menu_manual(selfe, context):
    #self : 呼び出し元のクラスインスタンス。C++でいうthisポインタ
    #context :カーソルを合わせた時のポップアップのカスタマイズなどに使用

    #トップバーの「エディターメニュー  」に項目（オペレーター）を追加
    selfe.layout.operator("wm.url_open_preset", text="Manual", icon='HELP')


classes = (
    MYADDON_OT_stretch_vertex,
    MYADDON_OT_create_ico_sphere,
    TOPBAR_MT_my_menu,
    MYADDON_OT_export_scene,
    MYADDON_OT_add_filename,
    OBJECT_PT_file_name,
    OBJECT_PT_collider,
    MYADDON_OT_add_collider,
    MYADDON_OT_add_disabled_flag,
    OBJECT_PT_add_disabled_flag,
    MYADDON_OT_spawn_import_symbol,
    MYADDON_OT_spawn_create_symbol,
    MYADDON_OT_spawn_create_player_symbol,
    MYADDON_OT_spawn_create_enemy_symbol,
    
)

# アドオン有効化時コールバック
def register():
    for cls in classes:
        bpy.utils.register_class(cls)
        
    bpy.types.TOPBAR_MT_editor_menus.append(TOPBAR_MT_my_menu.submenu)
    #3Dビューに描画関数を追加
    DrawCollider.handle = bpy.types.SpaceView3D.draw_handler_add(DrawCollider.draw_collider, (), "WINDOW", "POST_VIEW")
    
    print("レベルエディタが有効化されました。")

# アドオン無効化時コールバック
def unregister():
   
    bpy.types.TOPBAR_MT_editor_menus.remove(TOPBAR_MT_my_menu.submenu)
    bpy.types.SpaceView3D.draw_handler_remove(DrawCollider.handle,"WINDOW")
   
    for cls in classes:
        bpy.utils.unregister_class(cls)
    print("レベルエディタが無効化されました。")

if __name__ == "__main__":
    register()
