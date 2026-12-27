import ctypes as C,os,time,sys
from pathlib import Path
folder=Path('D:/VLC');handle=os.add_dll_directory(str(folder));os.environ['VLC_PLUGIN_PATH']=str(folder/'plugins');lib=C.CDLL(str(folder/'libvlc.dll'));P=C.c_void_p;I=C.c_int;S=C.c_char_p
file=next(Path(os.environ.get('OUTPOST_EDIT_DIR','exports/v3')).glob('探秘*.mp4')).resolve()
def fn(name,r,*args):
 f=getattr(lib,'libvlc_'+name);f.restype=r;f.argtypes=args;return f
opts=[b'--ignore-config',b'--no-video-title-show',b'--aout=dummy',b'--avcodec-hw=none',b'--no-drop-late-frames',b'--no-skip-frames',b'--no-spu',b'--quiet'];print('VLC',fn('get_version',S)(),flush=True)
params=(S*len(opts))(*opts);inst=fn('new',P,I,C.POINTER(S))(len(opts),params);assert inst
media=fn('media_new_path',P,P,S)(inst,str(file).encode());assert media
player=fn('media_player_new_from_media',P,P)(media);assert player
buf=C.create_string_buffer(1920*1088*4+64);addr=(C.addressof(buf)+31)&~31;frames=0
@C.CFUNCTYPE(P,P,C.POINTER(P))
def lock(o,planes):
 global frames
 planes[0]=addr;frames+=1;return None
@C.CFUNCTYPE(None,P,P)
def show(o,p):pass
fn('video_set_callbacks',None,P,P,P,P,P)(player,lock,None,show,None);fn('video_set_format',None,P,S,I,I,I)(player,b'RV32',1920,1080,7680)
assert fn('media_player_play',I,P)(player)==0
state=fn('media_player_get_state',I,P);deadline=time.time()+290;high=0
while time.time()<deadline:
 st=state(player);high=max(high,fn('media_player_get_time',C.c_int64,P)(player))
 if st in (6,7):break
 time.sleep(.2)
print('libVLC state',st,'video callbacks',frames,'last ms',high,flush=True)
fn('media_player_stop',None,P)(player);fn('media_player_release',None,P)(player);fn('media_release',None,P)(media);fn('release',None,P)(inst)
assert st==6 and frames>=6000 and high>249000
