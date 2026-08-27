import os
import json
import dashscope
from dashscope.audio.tts import SpeechSynthesizer

# 获取项目根目录
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 读取JSON文件
def load_storyboard():
    with open(os.path.join(project_root, 'data', 'storyboard_template.json'), 'r', encoding='utf-8') as f:
        storyboard = json.load(f)
    return storyboard

# 保存JSON文件
def save_storyboard(storyboard):
    with open(os.path.join(project_root, 'data', 'storyboard.json'), 'w', encoding='utf-8') as f:
        json.dump(storyboard, f, ensure_ascii=False, indent=2)

# TTS生成函数
def generate_tts(storyboard):
    api_key = os.getenv('DASHSCOPE_API_KEY')
    if not api_key:
        raise Exception("请设置环境变量 DASHSCOPE_API_KEY")
    
    os.makedirs(os.path.join(project_root, 'assets', 'audio'), exist_ok=True)  # 确保 assets/audio 目录存在
    
    for scene in storyboard:
        narration = scene['narration']
        audio_file = os.path.join(project_root, 'assets', 'audio', f"scene_{scene['scene_id']}.mp3")
        if os.path.exists(audio_file):
            print(f"已存在，跳过：{audio_file}")
            scene['audio_file'] = audio_file
            continue
        try:
            dashscope.api_key = api_key
            result = SpeechSynthesizer.call(model='sambert-zhichu-v1', text=narration, format='mp3', sample_rate=16000)
            audio_data = result.get_audio_data()
            if audio_data is not None:
                with open(audio_file, 'wb') as f:
                    f.write(audio_data)
                print(f"已生成 {audio_file}")
                scene['audio_file'] = audio_file  # 更新JSON中的audio_file字段
        except Exception as e:
            print(f"生成 {audio_file} 失败: {e}")

if __name__ == '__main__':
    sb = load_storyboard()
    generate_tts(sb)
    save_storyboard(sb)