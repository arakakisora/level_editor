import bpy
import gpu
import copy
import mathutils
import gpu_extras.batch

# 3Dビューにコライダーを描画するクラス
class DrawCollider:
    """3Dビューにコライダーを描画するクラス"""
    handle = None

    def draw_collider():
    
       # 各頂点の、オブジェクト中心からのオフセット
        offsets = [
            [-0.5, -0.5, -0.5],  # 左下前
            [+0.5, -0.5, -0.5],  # 右下前
            [-0.5, +0.5, -0.5],  # 左上前
            [+0.5, +0.5, -0.5],  # 右上前
            [-0.5, -0.5, +0.5],  # 左下奥
            [+0.5, -0.5, +0.5],  # 右下奥
            [-0.5, +0.5, +0.5],  # 左上奥
            [+0.5, +0.5, +0.5],  # 右上奥
        ]   
        size=[2,2,2]
        # 頂点データ
        vertices = {"pos": []}
        # インデックスデータ（タプル形式）
        indices = []
        
        #現在シーンのオブジェクトを走査
        for object in bpy.context.scene.objects:
            
            # オブジェクトがコライダーを持っていない場合はスキップ
            if "collider" not in object:
                continue
            
            #中心点、サイズを変数宣言
            center = mathutils.Vector((0.0, 0.0, 0.0))
            size = mathutils.Vector((2.0, 2.0, 2.0))
            #プロパティから値を取得
            center[0] = object["collider_center"][0]
            center[1] = object["collider_center"][1]
            center[2] = object["collider_center"][2]
            size[0] = object["collider_size"][0]
            size[1] = object["collider_size"][1]
            size[2] = object["collider_size"][2]

            #追加前の頂点数
            start = len(vertices["pos"])
            for offset in offsets:
                # オフセットを適用して頂点座標を計算
                pos=copy.copy(center)
                pos.x += offset[0] * size[0]
                pos.y += offset[1] * size[1]
                pos.z += offset[2] * size[2]
                #ローカル座標をワールド座標に変換
                pos = object.matrix_world @ pos
                # 頂点データに追加
                vertices["pos"].append(pos)
            
                # 前面を構成する辺の頂点インデックス
                indices.append([start + 0, start + 1])
                indices.append([start + 2, start + 3])
                indices.append([start + 0, start + 2])
                indices.append([start + 1, start + 3])

                # 奥面を構成する辺の頂点インデックス
                indices.append([start + 4, start + 5])
                indices.append([start + 6, start + 7])
                indices.append([start + 4, start + 6])
                indices.append([start + 5, start + 7])

                # 手前と奥を繋ぐ辺の頂点インデックス
                indices.append([start + 0, start + 4])
                indices.append([start + 1, start + 5])
                indices.append([start + 2, start + 6])
                indices.append([start + 3, start + 7])
        
        # シェーダ取得（4.1対応）
        shader = gpu.shader.from_builtin("UNIFORM_COLOR")
        # バッチ生成
        batch = gpu_extras.batch.batch_for_shader(shader, "LINES", vertices, indices=indices)
        # シェーダ設定と描画
        color=[0.5, 1.0, 1.0, 1.0]
        shader.bind()
        shader.uniform_float("color", color)  # 水色
        batch.draw(shader)