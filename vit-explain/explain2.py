import torch
import json
import os
from datetime import datetime
db_file_path = 'data2.json'
params_file_path = 'params.json'
params = {
    0: "New crown Pneumonia",
    1: "Non-small cell lung cancer",
    2: "normal",
    3: "Squamous cell carinoma of lung",
    4: "Common pneumonia",
    5: "LSCC"
}
db_init = {
    "total": 0,
    "statistics": [
        {
            "class_id": 0,
            "disease_name": "New crown Pneumonia",
            "prediction_counts": 0,
            "right_counts": 0,
            "wrong_counts": 0,
            "accuracy_rate": 1
        },
        {
            "class_id": 1,
            "disease_name": "Non-small cell lung cancer",
            "prediction_counts": 0,
            "right_counts": 0,
            "wrong_counts": 0,
            "accuracy_rate": 1
        },
        {
            "class_id": 2,
            "disease_name": "normal",
            "prediction_counts": 0,
            "right_counts": 0,
            "wrong_counts": 0,
            "accuracy_rate": 1
        },
        {
            "class_id": 3,
            "disease_name": "Squamous cell carcinoma of lung",
            "prediction_counts": 0,
            "right_counts": 0,
            "wrong_counts": 0,
            "accuracy_rate": 1
        },
        {
            "class_id": 4,
            "disease_name": "Common pneumonia",
            "prediction_counts": 0,
            "right_counts": 0,
            "wrong_counts": 0,
            "accuracy_rate": 1
        },
        {
            "class_id": 5,
            "disease_name": "LSCC",
            "prediction_counts": 0,
            "right_counts": 0,
            "wrong_counts": 0,
            "accuracy_rate": 1
        }
    ],
    "data_list": {}
}
params = {
    0: {
        "class_id": 0,
        "right": True,
        "disease_name": "New crown Pneumonia",
        "advice_article": "Seek medical attention promptly if experiencing symptoms of COVID-19, such as fever, cough, and difficulty breathing. Follow public health guidelines for prevention and treatment."
    },
    1: {
        "class_id": 1,
        "right": True,
        "disease_name": "Non-small cell lung cancer",
        "advice_article": "Early detection and personalized treatment plans are crucial for Non-small cell lung cancer. Consult with a specialist for options including surgery, chemotherapy, radiation, or targeted therapy."
    },
    2: {
        "class_id": 2,
        "right": True,
        "disease_name": "normal",
        "advice_article": "Maintain a healthy lifestyle by eating a balanced diet, engaging in regular physical activity, getting adequate sleep, and managing stress. Regular health check-ups are also recommended."
    },
    3: {
        "class_id": 3,
        "right": True,
        "disease_name": "Squamous cell carcinoma of lung",
        "advice_article": "Treatment for Squamous cell carcinoma of lung may involve surgery, chemotherapy, and radiation therapy. Work closely with your medical team to develop a tailored treatment plan."
    },
    4: {
        "class_id": 4,
        "right": True,
        "disease_name": "Common pneumonia",
        "advice_article": "Prompt medical attention is important for Common pneumonia. Antibiotics may be prescribed, and rest and hydration are crucial for recovery."
    },
    5: {
        "class_id": 5,
        "right": True,
        "disease_name": "LSCC",
        "advice_article": "LSCC, often referring to Lung Squamous Cell Carcinoma, requires individualized treatment. Early stages may be treated with surgery, while advanced cases may necessitate chemotherapy, radiation, or immunotherapy."
    }
}
def ini_params():
    # 文件名
    filename = params_file_path
    # 检查文件是否存在
    if os.path.exists(filename):
        # 如果文件存在，则加载JSON数据
        with open(filename, 'r') as f:
            data = json.load(f)
            print("文件存在，已加载数据：", data)
    else:
        # 如果文件不存在，则创建一个空的字典
        data = params
        # 并将其保存为JSON文件
        with open(filename, 'w') as f:
            json.dump(data, f, indent=4)  # 使用indent参数来美化输出
        print("文件不存在，已创建并保存空字典。")
    return data
def init_db():
    # 文件名
    filename = db_file_path
    # 检查文件是否存在
    if os.path.exists(filename):
        # 如果文件存在，则加载JSON数据
        with open(filename, 'r') as f:
            data = json.load(f)
            print("文件存在，已加载数据：", data)
    else:
        # 如果文件不存在，则创建一个空的字典
        data = db_init
        # 并将其保存为JSON文件
        with open(filename, 'w') as f:
            json.dump(data, f, indent=4)  # 使用indent参数来美化输出
        print("文件不存在，已创建并保存空字典。")
def getData():
    # 文件名
    filename = db_file_path
    with open(filename, 'r') as f:
        data = json.load(f)
        tmp = list(data['data_list'].values())
        data['data_list']=tmp[::-1]
    return data
def getItem(list_id):
    # 文件名
    filename = db_file_path
    with open(filename, 'r') as f:
        data = json.load(f)
        item = data['data_list'][list_id]
    return item
def appendData(new_data,user={ 'name' : "ai_doctor" }):
    # 文件名
    filename = db_file_path
    with open(filename, 'r') as f:
        data = json.load(f)
    # 确保new_data包含必要的字段
    # required_keys = {"class_id", "right", "disease_name", "advice_article"}
    # if not required_keys.issubset(new_data.keys()):
    #     print("New data must include all required keys: id, right, disease_name, advice_article")
    class_id = new_data['class_id']
    print(data["statistics"][class_id]["disease_name"])
    print(new_data["disease_name"])
    if data["statistics"][class_id]["disease_name"] == new_data["disease_name"]:
        data['total'] += 1
        # 更新统计记录
        data["statistics"][class_id]["prediction_counts"] += 1
        if new_data["right"]:
            data["statistics"][class_id]["right_counts"] += 1
        else:
            data["statistics"][class_id]["wrong_counts"] += 1

            # 更新准确率（可选，因为每次添加都可能变化）
        if data["statistics"][class_id]["prediction_counts"] > 0:
            data["statistics"][class_id]["accuracy_rate"] = data["statistics"][class_id]["right_counts"] / data["statistics"][class_id]["prediction_counts"]
    else:
        # 如果没有找到对应的统计记录（理论上不应该发生，除非数据不一致）
        print(f"No statistics found for disease name: {new_data['disease_name']}")
    # 添加新数据项到data_list
    list_id = data['total']
    # if 'doctor' in new_data:
    #     ...
    # else:
    #     new_data['doctor']=user['name']
    new_data['id']=list_id
    # 获取当前时间
    now = datetime.now()
    # 格式化时间
    formatted_now = now.strftime("%Y-%m-%d %H:%M:%S")
    new_data['display_time']=formatted_now

    data["data_list"][list_id] = new_data

    with open(filename, 'w') as f:
        json.dump(data, f, indent=4)  # 使用indent参数来美化输出
    return list_id

def deleteData(list_id):
    # 文件名
    filename = db_file_path
    with open(filename, 'r') as f:
        data = json.load(f)
        if list_id in data["data_list"]:
            class_id = data["data_list"][list_id]["class_id"]
            if bool(data["data_list"][list_id]["right"]):
                data["statistics"][class_id]["right_counts"] -= 1
            else:
                data["statistics"][class_id]["wrong_counts"] -= 1
            data["statistics"][class_id]["prediction_counts"] -= 1
            if data["statistics"][class_id]["prediction_counts"] > 0:
                data["statistics"][class_id]["accuracy_rate"] = data["statistics"][class_id]["right_counts"] /  data["statistics"][class_id]["prediction_counts"]
            else:
                data["statistics"][class_id]["accuracy_rate"] = 1
            del(data["data_list"][list_id])
        else:
            # 如果没有找到对应的统计记录（理论上不应该发生，除非数据不一致）
            print(f"something error when delete Data: {new_data['disease_name']}")
    with open(filename, 'w') as f:
        json.dump(data, f, indent=4)  # 使用indent参数来美化输出
    return data
def updateData(list_id,new_data):
    # 文件名
    filename = db_file_path
    with open(filename, 'r') as f:
        data = json.load(f)
        class_id = new_data['class_id']
        if data["data_list"][list_id]["disease_name"] != new_data["disease_name"] or data["data_list"][list_id]["class_id"] != new_data["class_id"]:
            print(f"No statistics found for disease name: {new_data['disease_name']}")
            return {"msg":"error data unexpect "}
        if data["statistics"][class_id]["disease_name"] == new_data["disease_name"]:
            change=0
            if data["data_list"][list_id]["right"]==new_data["right"]:
                ...
            else:
                if new_data["right"]:
                    change=1
                else:
                    change=-1
                # 更新统计记录
                data["statistics"][class_id]["right_counts"] += change
                data["statistics"][class_id]["wrong_counts"] -= change
                # 更新准确率（可选，因为每次添加都可能变化）
                if data["statistics"][class_id]["prediction_counts"] > 0:
                    data["statistics"][class_id]["accuracy_rate"] = data["statistics"][class_id]["right_counts"] / data["statistics"][class_id]["prediction_counts"]
        else:
            # 如果没有找到对应的统计记录（理论上不应该发生，除非数据不一致）
            print(f"No statistics found for disease name: {new_data['disease_name']}")
        # 添加新数据项到data_list
        data["data_list"][list_id] = new_data
    with open(filename, 'w') as f:
        json.dump(data, f, indent=4)  # 使用indent参数来美化输出
    return data
def explain(out):
    # topk=out.topk(5,1,True,True)
    topk = out.topk(3, 1, True, True)
    # print(topk)

    k0 = torch.Tensor([[0, 3, 2]])
    k1 = torch.Tensor([[3, 0, 1]])
    k4 = torch.Tensor([[0, 3, 1]])
    k5 = torch.Tensor([[0, 2, 3]])
    if torch.equal(topk.indices, k1):
        r = params[1]
    elif torch.equal(topk.indices, k4):
        r = params[4]
    elif torch.equal(topk.indices, k5):
        r = params[5]
    else:
        r = params[int(topk.indices[0][0])]
    return r