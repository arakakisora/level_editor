import bpy

# オペレーター：オブジェクトに「無効フラグ（is_disabled）」を追加する
class MYADDON_OT_add_disabled_flag(bpy.types.Operator):
    """オブジェクトに無効フラグを追加する"""
    bl_idname = "myaddon.add_disabled_flag"          # 実行ID（スクリプトから呼び出す際に使う）
    bl_label = "無効フラグ追加"                       # ボタンやメニューに表示される名前
    bl_description = "このオブジェクトを無効としてマークします"  # ツールチップ説明
    bl_options = {"REGISTER", "UNDO"}                 # 「元に戻す」機能に対応

    def execute(self, context):
        obj = context.object                          # 現在アクティブなオブジェクトを取得
        if obj is not None:
            obj["is_disabled"] = True                 # カスタムプロパティとして「is_disabled = True」を追加
            self.report({'INFO'}, "Disabled flag added")  # 成功メッセージ表示
        else:
            self.report({'WARNING'}, "No active object")  # エラーメッセージ
            return {'CANCELLED'}                      # 実行失敗
        return {'FINISHED'}                           # 実行成功


# パネル：オブジェクトプロパティに「is_disabled」を表示する UI
class OBJECT_PT_add_disabled_flag(bpy.types.Panel):
    """オブジェクトの無効フラグパネル"""
    bl_idname = "OBJECT_PT_disabled"                 # パネルID（ユニーク）
    bl_label = "Disabled"                            # パネルの見出しラベル
    bl_space_type = "PROPERTIES"                     # 表示するエリア（ここでは右側のプロパティ）
    bl_region_type = "WINDOW"                        # 領域タイプ
    bl_context = "object"                            # オブジェクトのコンテキストで表示される

    def draw(self, context):
        layout = self.layout
        obj = context.object                         # アクティブなオブジェクトを取得

        if obj is not None:
            # もし 'is_disabled' プロパティがあればチェックボックスとして表示
            if "is_disabled" in obj:
                layout.prop(obj, '["is_disabled"]', text="Is Disabled")
                
            else:
                # なければ、追加ボタンを表示（オペレーター呼び出し）
                layout.operator(MYADDON_OT_add_disabled_flag.bl_idname)
        else:
            layout.label(text="No Active Object")    # オブジェクトが選ばれていない場合の表示
