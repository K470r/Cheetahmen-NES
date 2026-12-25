#!/usr/bin/env python3
"""Arma aplicar.html: la pagina que crea la ROM en el navegador. Lleva dentro el parche y ningun dato del juego.
Uso: python3 pagina.py Cheetahmen-NES.bps SHA1.txt aplicar.html"""
import sys,os,base64
def main():
    if len(sys.argv)!=4:raise SystemExit('Uso: python pagina.py Cheetahmen-NES.bps SHA1.txt aplicar.html')
    p,h,s=sys.argv[1:];t=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'pagina.html'),encoding='utf-8').read()
    t=t.replace('@PARCHE@',base64.b64encode(open(p,'rb').read()).decode()).replace('@SHA@',open(h).read().split()[0])
    open(s,'w',encoding='utf-8',newline='\n').write(t)
if __name__=='__main__':main()
