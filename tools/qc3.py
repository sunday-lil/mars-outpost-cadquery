from cut3 import *
import ctypes as C,time
probe=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(output)]));v,a=probe['streams'];print(output.stat().st_size,v['codec_name'],v['profile'],v['level'],v['pix_fmt'],v['avg_frame_rate'],v['nb_frames'],a['codec_name'],a['profile'],probe['format']['duration'],flush=True)
assert output.stat().st_size<50000000 and int(v['nb_frames'])==6024 and (v['width'],v['height'])==(1920,1080) and float(probe['format']['duration'])<=251.05
pts=np.array([float(x.split(',')[0]) for x in sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','frame=best_effort_timestamp_time','-of','csv=p=0',str(output)]).decode().splitlines() if x and x[0].isdigit()]);print('PTS error',max(abs(pts-np.arange(6024)/24)));assert max(abs(pts-np.arange(6024)/24))<.00001
proc=sp.Popen(ff+['-xerror','-i',str(output),'-vf','scale=320:180,format=gray','-f','rawvideo','-','-map','0:a','-f','null',os.devnull],stdout=sp.PIPE);report={}
for key,n,_,_ in takes:
 arr=np.frombuffer(proc.stdout.read(320*180*n),np.uint8).reshape(n,180,320).astype('f')[:,24:158,10:-10];lum=arr.mean((1,2));d=np.abs(np.diff(arr,axis=0)).mean((1,2));report[key]=[round(float(x),3) for x in (max(abs(np.diff(lum))),np.median(d),d.max())];print(key,*report[key],flush=True)
assert proc.wait()==0;(p/'stability.json').write_text(json.dumps(report,indent=2))

# Run tools/vlc3.py separately for the local VLC callback test.
