import os
import json

try:
    from moviepy.editor import *
    from moviepy.video import fx as vfx
except ImportError:
    from moviepy import *
    try:
        from moviepy.video import fx as vfx
    except ImportError:
        pass

# 获取项目根目录
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 路径处理函数
def abs_path(p):
    return p if os.path.isabs(p) else os.path.join(project_root, p)

# 读取JSON文件
def load_storyboard():
    storyboard_path = os.path.join(project_root, 'data', 'storyboard.json')
    with open(storyboard_path, 'r', encoding='utf-8') as f:
        storyboard = json.load(f)
    return storyboard

# 生成单个片段
def create_clip(scene):
    # 加载图片
    image_file = abs_path(scene['image_file'])
    image_clip = ImageClip(image_file)
    
    # 设置时长
    audio_file = abs_path(scene['audio_file'])
    if os.path.exists(audio_file):
        audio_clip = AudioFileClip(audio_file)
        duration = audio_clip.duration
    else:
        duration = scene['duration']
    
    # 调整图片大小
    image_clip = image_clip.resized(height=720)  # 保持比例居中裁剪
    image_clip = image_clip.cropped(x_center=image_clip.w/2, y_center=image_clip.h/2, width=1280, height=720)
    
    # 叠加字幕
    narration = scene['narration']
    text_clip = TextClip(
        text=narration,
        font_size=38,
        color='white',
        stroke_color='black',
        stroke_width=1,
        font='C:/Windows/Fonts/msyh.ttc',
        size=(1280, 720),
        method='caption'
    )
    if text_clip.size[1] > 720:  # 如果字幕高度超过720，降低字体大小
        text_clip = TextClip(
            text=narration,
            font_size=40,
            color='white',
            stroke_color='black',
            stroke_width=1,
            font='C:/Windows/Fonts/msyh.ttc',
            size=(1280, 720),
            method='caption'
        )
    text_clip = text_clip.with_position(lambda t: ('center', 720 - text_clip.h)).with_duration(duration + 0.8)
    
    # 配上音频
    if os.path.exists(audio_file):
        audio_clip = audio_clip.with_duration(duration)
        image_clip = image_clip.with_audio(audio_clip)
    
    # 设置图片片段的时长
    image_clip = image_clip.with_duration(duration + 0.8)
    
    # 合成片段
    clip = CompositeVideoClip([image_clip, text_clip]).with_duration(duration + 0.8)
    return clip

# 生成最终视频
def compose_video(storyboard):
    # 完整性校验
    for i, scene in enumerate(storyboard, start=1):
        if not os.path.exists(abs_path(scene['audio_file'])):
            print(f"缺少文件：第{i}个分镜的音频")
            return
        if not os.path.exists(abs_path(scene['image_file'])):
            print(f"缺少文件：第{i}个分镜的图片")
            return
    
    clips = []
    audio_clips = []
    for i, scene in enumerate(storyboard, start=1):
        print(f"正在合成第{i}个片段...")
        clip = create_clip(scene)
        clips.append(clip.without_audio())  # 去掉每个片段的音频
        audio_file = abs_path(scene['audio_file'])
        if os.path.exists(audio_file):
            audio_clip = AudioFileClip(audio_file).with_duration(clip.duration - 0.8)  # 补偿0.8秒
            audio_clips.append(audio_clip)
    
    # 添加转场效果（如果moviepy版本支持）
    try:
        from moviepy.video import fx as vfx
        for i in range(1, len(clips)):
            clips[i] = clips[i].with_effects([vfx.CrossFadeIn(0.8)])
        for i in range(len(clips) - 1):
            clips[i] = clips[i].with_effects([vfx.CrossFadeOut(0.8)])
        video_track = concatenate_videoclips(clips, method="compose", padding=-0.8)
    except Exception as e:
        print(f"转场失败({e})，降级为硬切")
        video_track = concatenate_videoclips(clips, method="compose")
    
    # 拼接音频轨
    audio_track = concatenate_audioclips(audio_clips)
    
    # 合体
    final_video = video_track.with_audio(audio_track)
    if abs(final_video.audio.duration - video_track.duration) < 0.5:
        print(f"视频轨{video_track.duration:.2f}s 音频轨{audio_track.duration:.2f}s")
    else:
        final_video = final_video.with_duration(audio_track.duration)
    
    # 添加背景音乐
    bgm_file = abs_path('assets/music/bgm.mp3')
    if os.path.exists(bgm_file):
        bgm = AudioFileClip(bgm_file).with_volume_scaled(0.3).with_duration(final_video.duration)
        try:
            from moviepy.audio import fx as afx
            bgm = bgm.with_effects([afx.AudioFadeOut(2.0)])
        except ImportError:
            pass
        final_video = final_video.with_audio(CompositeAudioClip([final_video.audio, bgm]))
    
    # 输出视频
    output_path = abs_path('output/final.mp4')
    print("视频导出中...")
    final_video.write_videofile(output_path, fps=24, codec='libx264', audio_codec='aac', preset='medium', threads=4)

if __name__ == '__main__':
    sb = load_storyboard()
    compose_video(sb)