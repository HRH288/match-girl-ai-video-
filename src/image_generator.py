import os
import json
import requests
from dashscope import ImageSynthesis

# 获取项目根目录
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 读取JSON文件
def load_storyboard():
    storyboard_path = os.path.join(project_root, 'data', 'storyboard.json')
    if not os.path.exists(storyboard_path):
        storyboard_path = os.path.join(project_root, 'data', 'storyboard_template.json')
    with open(storyboard_path, 'r', encoding='utf-8') as f:
        storyboard = json.load(f)
    return storyboard

# 保存JSON文件
def save_storyboard(storyboard):
    with open(os.path.join(project_root, 'data', 'storyboard.json'), 'w', encoding='utf-8') as f:
        json.dump(storyboard, f, ensure_ascii=False, indent=2)

# 图像生成函数
def generate_images(storyboard):
    api_key = os.getenv('DASHSCOPE_API_KEY')
    if not api_key:
        raise Exception("请设置环境变量 DASHSCOPE_API_KEY")
    
    os.makedirs(os.path.join(project_root, 'assets', 'images'), exist_ok=True)  # 确保 assets/images 目录存在
    
    for scene in storyboard:
        image_prompt = scene['image_prompt']
        image_file = os.path.join(project_root, 'assets', 'images', f"scene_{scene['scene_id']}.png")
        if os.path.exists(image_file):
            print(f"已存在，跳过：{image_file}")
            scene['image_file'] = image_file
            continue
        try:
            print(f"正在生成 scene_{scene['scene_id']} 的图片...")
            rsp = ImageSynthesis.call(
                api_key=api_key,
                model='wanx-v1',
                prompt=image_prompt,
                n=1,
                size='1280*720'
            )
            if rsp.status_code == 200 and rsp.output and rsp.output.results:
                image_url = rsp.output.results[0].url
                img_resp = requests.get(image_url, timeout=60)
                with open(image_file, 'wb') as f:
                    f.write(img_resp.content)
                print(f"已生成 {image_file}")
                scene['image_file'] = image_file  # 更新JSON中的image_file字段
            else:
                raise Exception(f"API返回异常: code={rsp.status_code}, msg={rsp.message}")
        except Exception as e:
            print(f"生成 {image_file} 失败: {e}")

if __name__ == '__main__':
    sb = load_storyboard()
    generate_images(sb)
    save_storyboard(sb)