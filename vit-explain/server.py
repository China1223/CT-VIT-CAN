import matplotlib.pyplot as plt
import cv2
import numpy as np
import argparse
import sys
import torch
from PIL import Image
from torchvision import transforms
from vit_rollout import VITAttentionRollout
from vit_grad_rollout import VITAttentionGradRollout
import torch.nn as nn
from functools import partial
from torchvision import transforms
from timm.models.vision_transformer import VisionTransformer, _cfg
from explain import explain
from explain import *
import time


class Dict(dict):
    def __getattr__(self, key):
        return self.get(key)

    def __setattr__(self, key, value):
        self[key] = value


args = {}
args['use_cuda'] = False
# a['image_path'] = 'D:/share/vit/vit-explain/test/both.png'
# args['image_path'] = image_path
args['head_fusion'] = 'mean'
args['discard_ratio'] = '0.5'
args['category_index'] = 243
# args['category_index'] = 243

args = Dict(args)


def show_mask_on_image(img, mask):
    img = np.float32(img) / 255
    heatmap = cv2.applyColorMap(np.uint8(255 * mask), cv2.COLORMAP_JET)
    heatmap = np.float32(heatmap) / 255
    cam = heatmap + np.float32(img)
    cam = cam / np.max(cam)
    return np.uint8(255 * cam)


def show_img(img, show=True):
    return 
    if show == False:
        return
    if len(img.shape) == 3:
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    elif len(img.shape) == 2:
        img = cv2.cvtColor(img, cv2.COLOR_GRAY2RGB)
    plt.imshow(img)
    plt.axis('off')  # 关闭坐标轴
    plt.show()


def show_hist(img, title="Histogram of Image", show=True):
    if show == False:
        return
    pixel_values = img.ravel()
    pixel_counts, bin_edges = np.histogram(pixel_values, bins=256, range=[0, 256])

    # 显示直方图
    plt.figure(figsize=(10, 6))
    plt.hist(pixel_values, bins=bin_edges, color='gray', edgecolor='black')
    plt.title(title)
    plt.xlabel('Pixel Values')
    plt.ylabel('Frequency')
    plt.xlim([0, 256])
    plt.show()


def pre_proccess(image, show=False):
    # 读取图片
    # image_path = 'D:/share/vit/vit-explain/test/4.png'
    # image_path = 'input.png'
    # image = cv2.imread(image_path)
    # 将图片转换为灰度图
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    show_img(gray, show)
    # 使用自适应二值化
    # 参数1表示使用自适应阈值方法，参数2表示方法中使用14x14的窗口大小，参数3表示常数1
    adaptive_threshold = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 11, 3)
    # cv2.imwrite('adaptive_threshold1.jpg', adaptive_threshold)

    adaptive_threshold = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 101, 3)
    show_img(adaptive_threshold, show)
    # 进行顶帽形态学操作
    tophat = cv2.morphologyEx(adaptive_threshold, cv2.MORPH_OPEN, np.ones((11, 11), np.uint8))
    tophat = cv2.morphologyEx(tophat, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
    # cv2.imwrite('adaptive_threshold3.jpg', tophat)
    show_img(tophat, show)
    # 进行反色
    inverse = 255 - tophat
    show_img(inverse, show)
    # 保存
    cv2.imwrite('inverse.jpg', inverse)
    # 使用inverse 作为遮罩，处理image
    masked = cv2.bitwise_and(image, image, mask=inverse)
    # cv2.imshow('Masked', masked)
    show_img(masked, show)
    cv2.imwrite('masked.jpg', masked)
    show_hist(masked, "orign", show)
    # 对mask 进行直方图均衡化
    masked = cv2.cvtColor(masked, cv2.COLOR_BGR2GRAY)
    proccessed_img = cv2.equalizeHist(masked)
    show_hist(proccessed_img, "proccessed_img", show)
    show_img(proccessed_img, show)
    return proccessed_img


# 加载模型
transform = transforms.Compose([
    transforms.Resize((256, 256)),
    transforms.CenterCrop(224),
    transforms.ToTensor(),
    # transforms.Normalize(mean=[0.5, 0.5, 0.5], std=[0.5, 0.5, 0.5]),
    transforms.Normalize(mean=[0.48, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
])
kwargs = {}
model = VisionTransformer(
    patch_size=16, embed_dim=192, depth=12, num_heads=3, mlp_ratio=4, qkv_bias=True,
    norm_layer=partial(nn.LayerNorm, eps=1e-6), **kwargs)
model.default_cfg = _cfg()
checkpoint_model = torch.load('./best_checkpoint.3.1.pth')
model.load_state_dict(checkpoint_model["model"])
for block in model.blocks:
    block.attn.fused_attn = False
if args.use_cuda:
    print("use cuda")
    model = model.cuda()
model.eval()

def cam_classify(image_path):
    print(image_path)
    show_img(cv2.imread(image_path))
# image_path='D:/share/vit/deit/Data/train/squamous.cell.carcinoma_left.hilum_T1_N2_M0_IIIa/sq5.png'
    image = cv2.imread(image_path)
    proccessed_img = pre_proccess(image)
    # proccessed_img= cv2.cvtColor(image,cv2.COLOR_RGB2GRAY)
    img = Image.fromarray(cv2.cvtColor(proccessed_img,cv2.COLOR_GRAY2RGB))
    input_tensor = transform(img).unsqueeze(0)
    if args.use_cuda:
        input_tensor = input_tensor.cuda()
    r = cv2.hconcat([image, cv2.cvtColor(proccessed_img,cv2.COLOR_GRAY2RGB)])
    # show_img(r)
    model.eval()
    out = model(input_tensor)
    print(out.topk(3, 1, True, True))
    result = explain(out)
    print("result : {}".format(result))
    # print(result['id'])
    args.category_index = int(result['class_id'])
    if args.category_index is None:
        attention_rollout = VITAttentionRollout(model, head_fusion=args.head_fusion,discard_ratio=args.discard_ratio)
        mask = attention_rollout(input_tensor)
        name = "cam_attention_rollout_{}_{}.png".format(args.discard_ratio, args.head_fusion)
    else:
        grad_rollout = VITAttentionGradRollout(model, discard_ratio=args.discard_ratio)
        mask = grad_rollout(input_tensor, args.category_index)
        name = "cam_grad_rollout_{}_{}_{}.png".format(args.category_index,args.discard_ratio, args.head_fusion)
    np_img = np.array(img)[:, :, ::-1]
    # show_img(mask)
    mask = cv2.resize(mask, (np_img.shape[1], np_img.shape[0]))
    mask = show_mask_on_image(np_img, mask)
    # show_img(mask)
    # result = cv2.hconcat([image, mask])
    result_path = image_path+'result.jpg'
    cv2.imwrite(result_path, mask)
    result['result_path']=result_path
    result['image_path']=image_path
    return result
# image_path='D:/share/vit/vit-explain/test/5-1.png'
image_path='Uploads/0-1.png'
result=cam_classify(image_path)
# print(result_path)
show_img(cv2.imread(result['result_path']))

from flask import Flask, request, jsonify
from werkzeug.utils import secure_filename
import os
import json
from explain import *
import base64
import time
import io
from PIL import Image
import mimetypes

ini_params()
init_db()

# 假设的模拟函数，用于疾病识别
# def recognize_disease(image_path):
#     # 这里只是模拟，实际情况应该是复杂的图像处理和模型预测
#     disease_name = "模拟疾病"
#     advice_article = "这是一篇关于模拟疾病的详细建议文章。"
#     # 假设处理后的图片与原图相同，实际应用中可能有所不同
#     processed_image_path = image_path  # 实际应用中可能需要修改图片并保存
#     return disease_name, advice_article, processed_image_path

app = Flask(__name__)
UPLOAD_FOLDER = 'static/Uploads/'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER


def get_file_mime_type(filename):
    return mimetypes.guess_type(filename)[0]


@app.route('/vitexplain2', methods=['GET', 'POST'])
def vitexplain2():
    data = request.get_json()
    image_path = data['image_path']
    result = cam_classify(image_path)
    return jsonify({
        'status': 'success',
        'data': result,
        'message': '疾病识别成功并返回相关信息'
    })


@app.route('/save_explain', methods=['GET', 'POST'])
def save_explain():
    data = request.get_json()
    if 'id' in data:
        list_id = data["id"]
        list_id = str(list_id)
        result = updateData(list_id, data)
    else:
        list_id = appendData(data)
    return jsonify({
        'status': 'success',
        'data': data,
        'list_id': list_id,
        'message': 'save success'
    })


@app.route('/vitexplain', methods=['POST'])
def vitexplain():
    if 'file' not in request.files:
        return jsonify({'status': 'error', 'message': 'No file part'}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({'status': 'error', 'message': 'No selected file'}), 400

    if file:
        filename = secure_filename(file.filename)
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        print(file_path)
        # result=cam_classify(file_path)
        list_id = appendData(result)
        print(result)
        show_img(cv2.imread(result['result_path']))

        return jsonify({
            'status': 'success',
            'data': result,
            'list_id': list_id,
            'message': '疾病识别成功并返回相关信息'
        })
    # @app.route('/vitexplain', methods=['POST','GET'])


# def updateVitexplain():
#         return jsonify({
#             'status': 'success',
#             'data': result,
#             'message': '疾病识别成功并返回相关信息'
#         })

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    if file:
        filename = str(time.time()) + secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        # 将文件读取为二进制数据，并转换为Base64编码
        with open(filepath, "rb") as image_file:
            encoded_string = base64.b64encode(image_file.read()).decode('utf-8')
            encoded_string = 'data:{};base64,{}'.format(get_file_mime_type(filepath), encoded_string)

            # 返回结果
        return jsonify({
            'image_path': filepath,  # 注意：这里只是文件名，不是完整路径
            'base64': encoded_string
        })


@app.route('/uploads', methods=['GET', 'POST'])
def upload_file2():
    if request.method == 'POST':
        f = request.files['file']
        print(request.files)
        filePath = app.config['UPLOAD_FOLDER'] + str(time.time()) + secure_filename(f.filename)
        f.save(filePath)
        # 读取文件并转换为Base64
        with open(filePath, "rb") as image_file:
            encoded_string = base64.b64encode(image_file.read()).decode('utf-8')

        return jsonify({
            "status": "success",
            'filepath': filePath,
            'base64': 'data:image/{};base64,{}'.format(file.mimetype, encoded_string)
        })

        # return jsonify({
        #         "status": "success",
        #         "data": filePath
        #     })
    else:
        return jsonify({
            "status": "error",
            "data": "{}"
        })


@app.route('/get_data', methods=['POST', 'GET'])
def get_data():
    data = getData()
    return jsonify({
        "status": "success",
        "data": data
    })


@app.route('/get_item/<int:list_id>', methods=['POST', 'GET'])
def get_item(list_id):
    list_id = str(list_id)
    data = getItem(list_id)
    return jsonify({
        "status": "success",
        "data": data
    })


@app.route('/update_data/<int:list_id>', methods=['POST'])
def update_data_with_path_variable(list_id):
    # 现在 list_id 是一个路径变量，它已经是一个整数了
    # 检查是否提交了 JSON 数据
    list_id = str(list_id)
    if not request.is_json:
        return jsonify({'error': 'No JSON data provided'}), 400

        # 从 JSON 中获取数据
    data = request.json

    # 检查是否收到了data
    if not data:
        return jsonify({"error": "No data provided"}), 400
    result = updateData(list_id, data)

    # 返回一个响应
    return jsonify({'status': 'success', 'message': 'Data updated successfully', 'list_id': list_id, 'data': data}), 200


@app.route('/del_data/<int:list_id>', methods=['POST'])
def del_data(list_id):
    # 现在 list_id 是一个路径变量，它已经是一个整数了
    # 检查是否提交了 JSON 数据
    list_id = str(list_id)
    result = deleteData(list_id)
    # 返回一个响应
    return jsonify(
        {'status': 'success', 'message': 'Data delete successfully', 'list_id': list_id, 'data': result}), 200


# 假设的 tokens 字典，用于模拟数据库中的用户 token
tokens = {
    'admin': {
        'token': 'admin-token'
    },
    'editor': {
        'token': 'editor-token'
    }
}


@app.route('/vue-element-admin/user/login', methods=['POST', 'GET', 'OPTIONS'])
def login():
    # 尝试从请求体中获取 JSON 数据
    if not request.is_json:
        return jsonify({'code': 400, 'message': 'Bad Request: JSON body required'}), 400

        # 从 JSON 数据中提取 username
    username = request.json.get('username')
    if not username:
        return jsonify({'code': 400, 'message': 'Missing username in request body'}), 400

        # 查找 token
    token = tokens.get(username)

    # mock error: 如果找不到 token，则返回错误
    if not token:
        return jsonify({'code': 60204, 'message': 'Account and password are incorrect.'}), 401

        # 如果找到 token，则返回成功响应
    return jsonify({'code': 20000, 'data': token}), 200


# @app.route('/vue-element-admin/user/login', methods=['POST','GET','OPTIONS'] )
# def login():
#     # username = request.form['username']
#     # password = request.form['password']
#     # # 从 JSON 数据中提取 username
#     print("login")
#     print(request)
#     # # 查找 token
#     # token = tokens.get(username)

#     # # mock error: 如果找不到 token，则返回错误
#     # if not token:
#     #     return jsonify({'code': 60204, 'message': 'Account and password are incorrect.'}), 401

#     # 如果找到 token，则返回成功响应
#     return jsonify({'code': 20000, 'data': tokens}), 200

@app.route('/')
def hello():
    return '疾病识别'


# from flask_cors import CORS
if __name__ == '__main__':
    app.run(port="5001")
    # CORS(app)
