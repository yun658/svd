import gradio as gr
import librosa
from PIL import Image
from utils import image_to_bits, save_wav
from embed import embed
from extract import extract
from metrics import ber, nc, snr
from chaos import encrypt

wm_bits, shape = image_to_bits("watermark.png")
enc_bits = encrypt(wm_bits)

def do_embed(audio_file, snr0):
    y, _ = librosa.load(audio_file, sr=44100, mono=True)
    y_wm = embed(y, enc_bits, snr0=float(snr0))
    save_wav("tmp_watermarked.wav", y_wm)
    return "tmp_watermarked.wav", f"嵌入完成，SNR = {snr(y[:len(y_wm)], y_wm):.2f} dB（>20dB 即不可感知）"

def do_extract(audio_file):
    y, _ = librosa.load(audio_file, sr=44100, mono=True)
    img, bits = extract(y, len(wm_bits), shape)
    Image.fromarray(img).save("tmp_extracted.png")
    return "tmp_extracted.png", f"BER = {ber(wm_bits, bits):.2f}%  NC = {nc(wm_bits*255, img):.4f}"

with gr.Blocks(title="音频水印演示系统") as demo:
    gr.Markdown("# SVD 自适应鲁棒音频水印演示系统\n复现论文：A novel SVD-based adaptive robust audio watermarking algorithm (MTAP 2024)")
    with gr.Tab("嵌入水印"):
        a1 = gr.Audio(type="filepath", label="上传原始音频（≥10秒）")
        s1 = gr.Slider(30, 55, value=30, step=1, label="SNR0 参数 (dB)")
        b1 = gr.Button("嵌入", variant="primary")
        o1 = gr.Audio(type="filepath", label="含水印音频（可播放/下载）")
        t1 = gr.Textbox(label="结果", interactive=False)
        b1.click(do_embed, [a1, s1], [o1, t1])
    with gr.Tab("提取水印"):
        a2 = gr.Audio(type="filepath", label="上传含水印或被攻击的音频")
        b2 = gr.Button("提取", variant="primary")
        o2 = gr.Image(type="filepath", label="提取的水印图")
        t2 = gr.Textbox(label="结果", interactive=False)
        b2.click(do_extract, a2, [o2, t2])

demo.launch(server_name="0.0.0.0", server_port=7860)