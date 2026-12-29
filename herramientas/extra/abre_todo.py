import sys,struct; sys.path.insert(0,'herramientas'); from mem import mem; from pp import call
o=struct.unpack('<I',mem(0x8a15a4c,4))[0]; print(hex(o)); f=struct.unpack('<30I',mem(o+0xc,120)); print(f)
if max(f)<=1:
  for i in range(28):
      if f[i]!=1: call('memory.write_u32',address=o+0xc+4*i,value=1)
call('memory.write_u32',address=0x89a5710,value=0x03e00008); call('memory.write_u32',address=0x89a5714,value=0x24020001)
