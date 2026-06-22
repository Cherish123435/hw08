from flask import Flask, render_template, request, jsonify
import os
from dotenv import load_dotenv

# 加载密钥（现在不用也保留代码，不影响运行）
load_dotenv()

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = "static/upload"
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# 图片识别接口，接口内临时加载模型避开全局报错
@app.route("/detect", methods=["POST"])
def detect_img():
    from ultralytics import YOLO
    model = YOLO("yolov8s.pt", task="detect")
    file = request.files["img"]
    save_path = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
    file.save(save_path)
    result = model(save_path, conf=0.5)
    result[0].save(save_path)
    obj_names = set()
    for box in result[0].boxes:
        cls_id = int(box.cls[0])
        obj_names.add(model.names[cls_id])
    return jsonify({"img_url": save_path, "detect_result": list(obj_names)})

# 不用阿里云密钥的本地固定回答函数
def get_llm_answer(question, context):
    if "耳机" in question:
        return "无线蓝牙耳机售价399元，单次续航6小时，充电盒总续航24小时，支持IP54防水、主动降噪"
    elif "手机" in question:
        return "智能手机售价3299元，4500mAh电池66W快充，全国联保1年，支持5G、NFC人脸识别"
    elif "充电器" in question:
        return "66W快充充电器适配全系手机，30分钟充满，过热断电保护，质保12个月"
    else:
        return "暂无该商品相关资料"

# 首页
@app.route('/')
def index():
    return render_template("index.html")

# 问答接口，直接读取全部知识库
@app.route("/chat", methods=["POST"])
def chat():
    user_q = request.json["question"]
    all_text = ""
    know_path = "knowledge"
    for f in os.listdir(know_path):
        if f.endswith(".txt"):
            with open(os.path.join(know_path, f), "r", encoding="utf-8") as file:
                all_text += file.read() + "\n"
    reply = get_llm_answer(user_q, all_text)
    return jsonify({"reply": reply})

if __name__ == "__main__":
    app.run(debug=True)