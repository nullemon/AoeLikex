from PIL import Image
o=Image.new('RGB',(2048,1152))
for k,n in enumerate('1234'): o.paste(Image.open(f'/dev/shm/pl/{n}.png').convert('RGB').resize((1024,576)),(k%2*1024,k//2*576))
o.save('/dev/shm/pl/x.png')
