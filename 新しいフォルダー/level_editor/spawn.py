import bpy
import os
import bpy.ops

class SpawnNames():
    #インデックス
    PROTOTYPE = 0   #プロトタイプのオブジェクト名
    INSTANCE = 1    #量産時ののオブジェクト名
    FILENAME = 2    #ファイル名
    
    names = {}
    # names[“キー”] = (プロトタイプのオブジェクト名, 量産時のオブジェクト名, リソースファイル名)
    names["Enemy"] = ("PrototypeEnemySpawn", "EnemySpawn", "needle/needle.obj")
    names["Player"] = ("PrototypePlayerSpawn", "PlayerSpawn", "player/player.obj")

# オペレータ出現ポイントのシンボル読み込む
class MYADDON_OT_spawn_import_symbol(bpy.types.Operator):
    bl_idname = "myaddon.myaddon_ot_spawn_import_symbol"
    bl_label = "出現ポイントを追加"
    bl_description = "新しい出現ポイントを追加します"
    bl_options = {'REGISTER', 'UNDO'}
    
    prototype_object_name= "SpawnPointPrototype"
    object_name = "PlayerSpawn"

    #ファイルパスの設定
    def execute(self, context):
        print("出現ポイントをインポートしてます")

        #重複ロード防止
        spawn_objects = bpy.data.objects.get(SpawnNames.names[type][SpawnNames.PROTOTYPE])
        
        if spawn_objects is not None:
            print("すでに出現ポイントが存在します")
            return {'CANCELLED'}
        
        #スクリプトが配置されているディレクトリの名前を取得する
        addon_directory=os.path.dirname(__file__)
        #ディレクトリからのモデルファイルパスの相対パスを記述
        relative_path = "Player/player.obj"
        #合成してモデルファイルのフルパスを得る
        full_path = os.path.join(addon_directory, relative_path)
        #オブジェクトをインポート
        bpy.ops.wm.obj_import('EXEC_DEFAULT',
            filepath=full_path, display_type='THUMBNAIL',
           forward_axis='NEGATIVE_Z', up_axis='Y',)
        #回転を適用
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
        #アクティブなオブジェクトを取得
        object = bpy.context.active_object
        #オブジェクトの名前を変更
        object.name = SpawnNames.names[type][SpawnNames.PROTOTYPE]
        #オブジェクトの種類を設定
        object["type"] = MYADDON_OT_spawn_import_symbol.object_name
        #メモリ上には置いておくがシーンからは外す
        bpy.context.collection.objects.unlink(object)
        return {'FINISHED'}
    
    def execute(self, context):
        #Enemyオブジェクト読み込み
        self.load_obj("Enemy")
        #Playerオブジェクト読み込み
        self.load_obj("Player")
        return {'FINISHED'}
    

       

# オペレータ　出現ポイントのシンボルを作成・配置する
class MYADDON_OT_spawn_create_symbol(bpy.types.Operator):
    bl_idname = "myaddon.myaddon_ot_spawn_create_symbol"
    bl_label = "出現ポイントシンボルの作成"
    bl_description = "出現ポイントのシンボルを配置します"
    bl_options = {'REGISTER', 'UNDO'}
    object_name = "SpawnPointSymbol"

    #プロパティ
    type: bpy.props.StringProperty(name="Type", default="Player")

    def execute(self, context):
       #読み込み済みのコピー元オブジェクトを検索
       spawn_object=bpy.data.objects.get(SpawnNames.names[self.type][SpawnNames.PROTOTYPE])
       #まだ読み込んでいない場合
       if spawn_object is None:
            #読み込みオペレータを実行する
            bpy.ops.myaddon.myaddon_ot_spawn_import_symbol('EXEC_DEFAULT')
            #再建策。今度は見つかるはず
            spawn_object=bpy.data.objects.get(SpawnNames.names[self.type][SpawnNames.PROTOTYPE])

       print("出現ポイントのシンボルを作成します")
       #ブレンダーでの選択を解除する
       bpy.ops.object.select_all(action='DESELECT')
       #複製元の非表示オブジェクトを複製する
       object = spawn_object.copy()
       #複製したオブジェクトを現在のシーンにリンク（出現させる）
       bpy.context.collection.objects.link(object)
       #オブジェクト名を変更
       object.name = MYADDON_OT_spawn_create_symbol.object_name

       return {'FINISHED'}   

#自キャラ専用出現ポイントシンボル作成オペレータ
class MYADDON_OT_spawn_create_player_symbol(bpy.types.Operator):
    bl_idname = "myaddon.myaddon_ot_spawn_create_player_symbol"
    bl_label = "プレイヤー出現ポイントシンボルの作成"
    bl_description = "自キャラ専用出現ポイントのシンボルを配置します"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        bpy.ops.myaddon.myaddon_ot_spawn_create_symbol('EXEC_DEFAULT', type="Player")
        return {'FINISHED'}

#敵キャラ専用出現ポイントシンボル作成オペレータ
class MYADDON_OT_spawn_create_enemy_symbol(bpy.types.Operator):
    bl_idname = "myaddon.myaddon_ot_spawn_create_enemy_symbol"
    bl_label = "敵出現ポイントシンボルの作成"
    bl_description = "敵出現ポイントのシンボルを作成します"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        bpy.ops.myaddon.myaddon_ot_spawn_create_symbol('EXEC_DEFAULT', type="Enemy")
        return {'FINISHED'}