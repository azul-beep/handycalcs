# Utilidades comunes: leer cuadros chicos en gris con ffmpeg (sin OpenCV).
import subprocess, json, numpy as np
def probe(v):
    o = json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-count_packets',
        '-show_entries','stream=width,height,r_frame_rate,nb_read_packets:format=duration','-of','json',v]))
    s = o['streams'][0]; n, d = map(int, s['r_frame_rate'].split('/'))
    return {'w': s['width'], 'h': s['height'], 'fps': n / d, 'fps_txt': s['r_frame_rate'],
            'frames': int(s['nb_read_packets']), 'dur': float(o['format']['duration'])}
def frames(v, w=96, h=170, gray=True):
    """Devuelve todos los cuadros achicados (array N x h x w [x3])."""
    pix = 'gray' if gray else 'rgb24'; c = 1 if gray else 3
    raw = subprocess.check_output(['ffmpeg','-v','error','-i',v,'-vf',f'scale={w}:{h}:flags=area','-f','rawvideo','-pix_fmt',pix,'-'])
    a = np.frombuffer(raw, np.uint8)
    return a.reshape(-1, h, w) if gray else a.reshape(-1, h, w, c)
def t_de(frame, fps):  # tiempo redondeado hacia abajo, para que no caiga un cuadro tarde
    return int(frame / fps * 1000) / 1000
