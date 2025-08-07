import bpy
import json
import math
import bpy_extras

# オペレーターシーンの出力
class MYADDON_OT_export_scene(bpy.types.Operator, bpy_extras.io_utils.ExportHelper):
    bl_idname = "myaddon.myaddon_ot_export_scene"
    bl_label = "シーン出力"
    bl_description = "シーン情報をExportします"
    #出力するファイルの拡張子
    filename_ext=".json"
    def export_json(self):
        """JSON形式でファイルに出力"""
        
        #保存する情報をまとめるdict
        json_object_root=dict()
        #ノード名
        json_object_root["name"] = "SCENE"
        #オブジェクトリスト作成
        json_object_root["objects"] = list()
        
        #シーン内全オブジェクト走査してパック
        for object in bpy.context.scene.objects:
            
            
            #親オブジェクトは無視
            if (object.parent):
                continue
            
            if object.get("is_disabled", False):
                #無効オプションが有効な場合は、スキップ
                continue
            #シーンのオブジェクト1個分のjSONオブジェクトを生成
            self.parse_scene_recursive_json(json_object_root["objects"], object, 0)
        
        #オブジェクトをJSON文字列にエンコード
        json_text=json.dumps(json_object_root, ensure_ascii=False, cls=json.JSONEncoder, indent=4)
        #コンソールに表示してみる
        print(json_text)
        
        #ファイルをテキスト形式で書き出し用にオープン
        #スコープを抜けると自動的にクローズされる
        with open(self.filepath, "wt", encoding="utf-8") as file:
            #ファイルに文字列を書き込む
            file.write(json_text)

    def parse_scene_recursive_json(self,data_parent, object, level):

        #シーンのオブジェクト1個分のjSONオブジェクトを生成
        json_object= dict()
        #オブジェクトの種類
      
        if"type"in object:
            #カスタムプロパティ'type'があれば登録
            json_object["type"] = object["type"]
        else:
            #カスタムプロパティ'type'がなければ、オブジェクトの種類を登録
            json_object["type"] = object.type   
        
        #オブジェクトの名前
        json_object["name"] = object.name
        
        
        #その他情報を取得
        #オブジェクトのローカルトランスフォーム行列から平行移動、回転、スケール
        trans,rot,scale=object.matrix_local.decompose()
        #回転をQuaternionからEuler（3軸での回転角）に変換
        rot = rot.to_euler()
        #ラジアンから度数法に変換
        rot.x = math.degrees(rot.x)
        rot.y = math.degrees(rot.y)
        rot.z = math.degrees(rot.z)
        #トランスフォーム情報を登録
        transform= dict()
        transform["translation"] = (trans.x, trans.y, trans.z)
        transform["rotation"] = (rot.x, rot.y, rot.z)
        transform["scale"] = (scale.x, scale.y, scale.z)
        #まとめて一個分のjsonオブジェクトに登録
        json_object["transform"] = transform
        
        #カスタムプロパティ'無効オプション'
        if "is_disabled" in object:
            json_object["is_disabled"] = object["is_disabled"]
        #カスタムプロパティ'file_name'があれば登録
        if "file_name" in object:
            json_object["file_name"] = object["file_name"]
        #カスタムプロパティ'collider'があれば登録
        if "collider" in object:
            collider = dict()
            collider["type"] = object["collider"]
            collider["center"] = object["collider_center"].to_list()
            collider["size"] = object["collider_size"].to_list()
            json_object["collider"] = collider

        #1個分のJSONオブジェクトを親オブジェクトに登録
        data_parent.append(json_object)
        
        #直接の子供リストを走査
        if len(object.children) > 0:
            #子供がいる場合は、再帰的に走査
            json_object["children"] = list()
            
            #子ノードへ進む
            for child in object.children:
                self.parse_scene_recursive_json(json_object["children"], child, level + 1)
        
        

    def export(self):
        """ファイルに出力"""
        print("シーン情報出力開始... %r" % self.filepath)

        # ファイルをテキスト形式で書き出し用にオープン
        # スコープを抜けると自動的にクローズされる
        with open(self.filepath, "wt") as file:
            # ファイルに文字列を書き込む
            file.write("SCENE")
            
            for object in bpy.context.scene.objects:
                
                if (object.parent):
                    continue
                # is_disabled が True の場合はスキップ
                if object.get("is_disabled", False):
                    continue
                self.parse_scene_recursive(file, object, 0)

    def parse_scene_recursive(self, file, object, level):
        """シーン解析用再帰関数"""

        indent = ''
        for i in range(level):
            indent += "\t"

        # オブジェクト名書き込み
        self.write_and_print(file, indent + object.type)

        trans, rot, scale = object.matrix_local.decompose()
        # 回転を Quaternion から Euler（3軸での回転角）に変換
        rot = rot.to_euler()
        # ラジアンから度数法に変換
        rot.x = math.degrees(rot.x)
        rot.y = math.degrees(rot.y)
        rot.z = math.degrees(rot.z)

        # トランスフォーム情報を表示
        self.write_and_print(file, indent + "T(%f,%f,%f)" % (trans.x, trans.y, trans.z))
        self.write_and_print(file, indent + "R(%f,%f,%f)" % (rot.x, rot.y, rot.z))
        self.write_and_print(file, indent + "S(%f,%f,%f)" % (scale.x, scale.y, scale.z))
        #カスタムプロパティ’file_name’
        if "file_name" in object:
            self.write_and_print(file, indent + "N %s" % object["file_name"])
        #カスタムプロパティ'collider'
        if "collider" in object:
            self.write_and_print(file, indent + "C %s" % object["collider"])
            temp_str = indent + "CC %f,%f,%f"
            temp_str %= (object["collider_center"][0],
                        object["collider_center"][1],
                        object["collider_center"][2])
            self.write_and_print(file, temp_str)
            temp_str = indent + "CS %f,%f,%f"
            temp_str %= (object["collider_size"][0],
                        object["collider_size"][1],
                        object["collider_size"][2])
            self.write_and_print(file, temp_str)
        self.write_and_print(file, indent + 'END')
        self.write_and_print(file, '')

        for child in object.children:
            self.parse_scene_recursive(file, child, level + 1)

    def write_and_print(self, file, str):
        print(str)
        file.write(str)
        file.write('\n')

    def execute(self, context):
        print("シーン情報をExportします")
       
        # シーン内の全オブジェクトについて
        for object in bpy.context.scene.objects:
            print(object.type + " - " + object.name)
            # ローカルトランスフォーム行列から平行移動、回転、スケール
            # 型は、Vector,Quaternion,Vector
            trans, rot, scale = object.matrix_local.decompose()
            # 回転をQuternionからEulerに変換
            rot = rot.to_euler()
            # ラジアンから度数法に変換
            rot.x = math.degrees(rot.x)
            rot.y = math.degrees(rot.y)
            rot.z = math.degrees(rot.z)
            # トランスフォーム情報を表示
            print("Trans(%f,%f,%f)" % (trans.x, trans.y, trans.z))
            print("Rot(%f,%f,%f)" % (rot.x, rot.y, rot.z))
            print("Scale(%f,%f,%f)" % (scale.x, scale.y, scale.z))

            # 親オブジェクトの名前を表示
            if object.parent:
                print("Parent:" + object.parent.name)

            print()

        self.export_json()

        print("シーン情報をExportしました")
        self.report({'INFO'}, "シーン情報をExportしました")

        return {'FINISHED'}