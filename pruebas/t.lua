local n=0
local shots={[100]=1,[700]=1,[1500]=1,[2600]=1,[3000]=1,[3700]=1,[4400]=1}
emu.speedmode("maximum")
while n<4500 do
 if n>=2900 and n<2906 then joypad.set(1,{start=true}) end
 if n>=3350 and n<3356 then joypad.set(1,{start=true}) end
 if n>=3500 then joypad.set(1,{right=true}) end
 emu.frameadvance(); n=n+1
 if shots[n] then gui.savescreenshotas("/tmp/w/o/fc_"..string.format("%04d",n)..".png") end
end
emu.exit()
os.exit()
