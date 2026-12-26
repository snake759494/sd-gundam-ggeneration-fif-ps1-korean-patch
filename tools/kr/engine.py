# EXE 엔진 수정: 파일 이름표→24비트 해시, 한글 글리프, 반 칸 공백
import struct,sys
from charset import *
from disc import RAW as RAWN,R as ROOT
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from masm import asm
BASE=0x80010000; TB=0x80014C78; END=0x8001E154
def fhash():
    for m in range(33,2000,2):
        H=[]
        for n in RAWN:
            v=0
            for c in n: v=(v*m+c)&0xffffff
            H.append(v)
        if len(set(H))==len(H): return m,H
FT=ImageFont.truetype(ROOT+'/tools/Galmuri14.ttf',15)
def glyph(c):
    """14×14 비트 글리프(25바이트). 갈무리14 원래 크기 그대로"""
    o=np.zeros((14,14),bool)
    if c=='\u3000': return o
    if c in '.,':
        o[11:13,1:3]=1
        if c==',': o[13,1]=1
        return o
    im=Image.new('1',(32,32),0); d=ImageDraw.Draw(im); d.fontmode='1'; d.text((8,8),c,font=FT,fill=1)
    a=np.array(im).astype(np.uint8)>0; o=a[9:23,9:23]; assert o.sum()==a.sum(),c
    return o
HOOK4={}
def patch(e):
    e=bytearray(e); w=lambda a,b: e.__setitem__(slice(a-BASE,a-BASE+len(b)),b)
    m,H=fhash(); T=b''.join(v.to_bytes(3,'little') for v in H); T+=b'\0'*(-len(T)%4)
    G=b''
    Q=[[int(''.join('1' if v else '0' for v in x),2)<<1 for x in glyph(c)] for c in BIG[:NB]]   # 행 무늬 사전 + 글자마다 14바이트
    V=sorted({x for q in Q for x in q}); assert len(V)<=256; VI={x:i for i,x in enumerate(V)}
    G=b''.join(struct.pack('>H',x) for x in V)+b''.join(bytes(VI[x] for x in q) for q in Q); ng=2*len(V)
    e[TB-BASE:END-BASE]=b'\0'*(END-TB)
    gp=TB+len(T); buf=(gp+len(G)+7)&~3; tab=buf+32; acc=tab+256; code=acc+4
    w(TB,T); w(gp,G)
    hl=lambda a:((a+0x8000)>>16&0xffff,(a&0xffff)-(0x10000 if a&0x8000 else 0))
    D=dict(m=m)
    for n,v in dict(tb=TB,g=gp,buf=buf,tab=tab,acc=acc,cnt=0x800a6f38).items(): D[n+'h'],D[n+'l']=hl(v)
    # 파일 이름 → 번호
    s=f'''
 lui $t3,{D['tbh']}
 addiu $t3,$t3,{D['tbl']}
 move $t0,$zero
 addiu $t4,$zero,{m}
1: lbu $t1,0($a0)
 addiu $a0,$a0,1
 beqz $t1,2f
 nop
 multu $t0,$t4
 mflo $t0
 b 1b
 addu $t0,$t0,$t1
2: sll $t0,$t0,8
 lui $t2,{D['cnth']}
 lh $t2,{D['cntl']}($t2)
 move $v0,$zero
3: lwr $t1,0($t3)
 lwl $t1,3($t3)
 addiu $t3,$t3,3
 sll $t1,$t1,8
 beq $t1,$t0,4f
 addiu $v0,$v0,1
 bne $v0,$t2,3b
 nop
 addiu $sp,$sp,-24
 sw $ra,16($sp)
 jal 0x80072208
 addiu $a0,$zero,1
 lw $ra,16($sp)
 addiu $sp,$sp,24
4: jr $ra
 addiu $v0,$v0,-1
'''
    b=asm(s,0x80059ffc); assert len(b)<=0x8005a104-0x80059ffc; w(0x80059ffc,b)
    pc=[code]
    def put(s):
        b=asm(s,pc[0]); a=pc[0]; w(a,b); pc[0]+=len(b); assert pc[0]<=END; return a
    # v0=글자코드(BE) → v0=1 반칸 (t8,t9만 사용)
    half=put(f'''
 lbu $t8,0($v0)
 lbu $v0,1($v0)
 sll $t8,$t8,8
 or $v0,$v0,$t8
 ori $t8,$zero,0x8140
 beq $v0,$t8,1f
 ori $t8,$zero,0x989f
 beq $v0,$t8,1f
 ori $t8,$zero,0x98a0
 beq $v0,$t8,1f
 ori $t8,$zero,{lin(OFF)}
 sltu $t8,$v0,$t8
 bnez $t8,2f
 move $v0,$zero
 jr $ra
 addiu $v0,$zero,2
1: addiu $v0,$zero,1
2: jr $ra
 nop
''')
    # 글리프: a0=글자 포인터
    gl=put(f'''
 lbu $t0,0($a0)
 lbu $t1,1($a0)
 addiu $t2,$t0,-0x98
 bltz $t2,9f
 sltiu $t3,$t0,0xe0
 bnez $t3,1f
 nop
 addiu $t2,$t2,-0x40
1: sll $t3,$t2,2
 subu $t3,$t3,$t2
 sll $t3,$t3,4
 subu $t3,$t3,$t2
 sll $t2,$t3,2
 addiu $t1,$t1,-0x40
 sltiu $t3,$t1,0x40
 bnez $t3,2f
 addu $t2,$t2,$t1
 addiu $t2,$t2,-1
2: addiu $t2,$t2,-94
 bltz $t2,9f
 slti $t3,$t2,{OFF}
 bnez $t3,3f
 nop
 addiu $t2,$t2,-{OFF}
3: slti $t3,$t2,{NB}
 beqz $t3,9f
 sll $t3,$t2,4
 sll $t2,$t2,1
 subu $t3,$t3,$t2
 lui $t2,{D['gh']}
 addiu $t2,$t2,{D['gl']}
 addiu $t0,$t2,{ng}
 addu $t0,$t0,$t3
 lui $v0,{D['bufh']}
 addiu $v0,$v0,{D['bufl']}
 addiu $t1,$v0,0
 addiu $t4,$zero,14
4: lbu $t7,0($t0)
 addiu $t0,$t0,1
 sll $t7,$t7,1
 addu $t7,$t7,$t2
 lbu $t3,0($t7)
 lbu $t7,1($t7)
 sb $t3,0($t1)
 sb $t7,1($t1)
 addiu $t4,$t4,-1
 bnez $t4,4b
 addiu $t1,$t1,2
 jr $ra
 sh $zero,0($t1)
9: addiu $sp,$sp,-0x20
 j 0x8006b0e4
 sw $ra,0x18($sp)
''')
    w(0x8006b0dc,asm(f'j {gl}\nnop',0x8006b0dc))
    # 칸 올릴 때 반칸 여부 기록
    h1=put(f'''
 addiu $sp,$sp,-24
 sw $ra,16($sp)
 lw $v0,0x2c($s0)
 jal {half}
 nop
 andi $t0,$a1,0xf0
 andi $t1,$a0,0xf0
 srl $t1,$t1,4
 or $t0,$t0,$t1
 lui $t1,{D['tabh']}
 addu $t0,$t0,$t1
 sb $v0,{D['tabl']}($t0)
 lw $ra,16($sp)
 j 0x8006c938
 addiu $sp,$sp,24
''')
    w(0x8006cf1c,asm(f'jal {h1}',0x8006cf1c)[:4])
    def disp(gpv,hi):
        return put(f'''
 {'sll $t3,$t2,1' if hi else 'move $t3,$t2'}
 addu $v0,$v0,$t3
 lui $t4,{D['acch']}
 bnez $s0,1f
 lw $t3,{D['accl']}($t4)
 move $t3,$zero
1: nop
 subu $v0,$v0,$t3
 lbu $t5,0x40($sp)
 lbu $t6,0x41($sp)
 srl $t5,$t5,4
 andi $t6,$t6,0xf0
 or $t5,$t5,$t6
 lui $t6,{D['tabh']}
 addu $t5,$t5,$t6
 lbu $t5,{D['tabl']}($t5)
 lh $t6,0x10($s1)
 beqz $t5,2f
 addu $t6,$t6,{gpv}
 addiu $t6,$t6,1
 {'nop' if hi else 'srl $t6,$t6,1'}
 andi $t5,$t5,2
 beqz $t5,2f
 addu $t3,$t3,$t6
 addu $v0,$v0,$t6
 subu $t3,$t3,$t6
 subu $t3,$t3,$t6
2: jr $ra
 sw $t3,{D['accl']}($t4)
''')
    h2=disp('$v1',0); h2h=disp('$a0',1)
    w(0x8006cc94,asm(f'jal {h2}\nmflo $t2',0x8006cc94)[:8])
    w(0x8006cbd8,asm(f'jal {h2h}\nmflo $t2',0x8006cbd8)[:8]); w(0x8006cbe0,b'\0'*4)
    # 진짜 빈 그림(원본 0x8009f450 은 '없는 글자' 무늬)
    pc[0]=(pc[0]+3)&~3; bl=pc[0]; pc[0]+=32; e[bl-BASE:bl-BASE+32]=b'\0'*32; blh,bll=hl(bl)
    # 스크롤 해설: x=8*(s0-반칸 수+합친 글자 수)
    def scr(rb,loop,end,draw):
        x=put(f'''
 addiu $sp,$sp,-24
 sw $ra,16($sp)
 move $t0,{rb}
 slti $t2,$s0,0x20
 bnez $t2,1f
 addu $t1,{rb},$s0
 addiu $t1,{rb},0x20
1: sll $t3,$s0,3
2: beq $t0,$t1,3f
 nop
 jal {half}
 move $v0,$t0
 beqz $v0,5f
 addiu $v0,$v0,-1
 beqz $v0,5f
 addiu $t3,$t3,-8
 addiu $t3,$t3,16
5: b 2b
 addiu $t0,$t0,2
3: slti $t2,$s0,0x20
 beqz $t2,4f
 nop
 jal {half}
 move $v0,$t0
 addiu $v0,$v0,-2
 bnez $v0,4f
 nop
 addiu $t3,$t3,8
4: move $a0,$t3
 lw $ra,16($sp)
 nop
 jr $ra
 addiu $sp,$sp,24
''')
        z=put(f'''
 slti $v0,$s0,0x20
 beqz $v0,1f
 addu $a0,$s0,{rb}
 j {loop}
 nop
1: jal {x}
 nop
 slti $t0,$a0,241
 beqz $t0,2f
 lui $v0,{blh}
 j {draw}
 addiu $v0,$v0,{bll}
2: j {end}
 nop
''')
        return x,z
    x,z=scr('$s4',0x8006e0b4,0x8006e194,0x8006e110)
    w(0x8006e164,asm(f'jal {x}\nnop',0x8006e164)); w(0x8006e188,asm(f'j {z}\nnop',0x8006e188))
    x,z=scr('$s3',0x8006e9ec,0x8006eadc,0x8006ea38)
    w(0x8006eab0,asm(f'jal {x}\nnop',0x8006eab0)); w(0x8006ead0,asm(f'j {z}\nnop',0x8006ead0))
    ptab=(pc[0]+3)&~3; pc[0]=ptab+22*22; e[ptab-BASE:pc[0]-BASE]=b'\0'*(22*22)
    pacc=pc[0]; pc[0]+=4; ph,pl=hl(ptab); qh,ql=hl(pacc)
    p1=put(f'''
 addiu $t0,$zero,2
 bne $a2,$t0,1f
 slti $t0,$a1,{OFF}
 bnez $t0,1f
 nop
 addiu $a1,$a1,-{OFF}
1: j 0x80130d74
 nop
''')
    row='''
 sll $t2,$t1,7
 sll $t3,$t1,5
 addu $t2,$t2,$t3
 sll $t3,$t1,3
 addu $t2,$t2,$t3
 addu $t2,$t2,$t1
 addu $t2,$t2,$t1
 addu $t2,$t2,$t1
 srl $t2,$t2,11
 sll $t3,$t2,4
 sll $t4,$t2,2
 addu $t3,$t3,$t4
 addu $t3,$t3,$t2
 addu $t3,$t3,$t2
'''
    # 미리 그려 두는 글상자(구조체가 스택에 있음)는 올리는 자리를 4점 단위로 옮김
    gs=pc[0]; pc[0]+=4; e[gs-BASE:gs-BASE+4]=b'\0'*4; gsh,gsl=hl(gs)
    p2=put(f'''
 lh $t0,0x38($s1)
 lh $t1,0x3a($s1)
 subu $t0,$a0,$t0
 move $t8,$t0
 subu $t1,$a1,$t1
 andi $t1,$t1,0xff
{row}
 sll $t4,$t0,7
 sll $t5,$t0,5
 addu $t4,$t4,$t5
 sll $t5,$t0,3
 addu $t4,$t4,$t5
 addu $t4,$t4,$t0
 addu $t4,$t4,$t0
 addu $t4,$t4,$t0
 srl $t4,$t4,9
 addu $t3,$t3,$t4
 srl $t4,$s1,4
 andi $t4,$t4,63
 sll $t4,$t4,9
 addu $t3,$t3,$t4
 lui $t4,0x8019
 addu $t3,$t3,$t4
 move $t5,$zero
 addiu $t0,$zero,3
 bne $s3,$t0,1f
 andi $t1,$s0,0xffff
 bnez $t1,3f
 nop
 b 3f
 addiu $t5,$zero,1
1: addiu $t0,$zero,2
 bne $s3,$t0,3f
 slti $t0,$t1,2
 bnez $t0,3f
 addiu $t5,$zero,1
 slti $t0,$t1,{OFF}
 bnez $t0,3f
 move $t5,$zero
 addiu $t5,$zero,2
3: lui $t4,0x801f
 sltu $t4,$s1,$t4
 bnez $t4,8f
 lui $t6,{gsh}
 bnez $t8,4f
 lw $t7,{gsl}($t6)
 move $t7,$zero
4: nop
 addiu $t4,$zero,2
 bne $t5,$t4,5f
 nop
 addiu $t7,$t7,1
5: addu $a0,$a0,$t7
 addiu $t4,$zero,1
 bne $t5,$t4,6f
 nop
 addiu $t7,$t7,-1
 addiu $t4,$zero,3
 beq $s3,$t4,7f
 addiu $t4,$zero,2
 bne $t1,$t4,6f
 nop
7: beqz $t8,6f
 addiu $t7,$t7,-1
 addiu $a0,$a0,-2
6: j 0x801315f8
 sw $t7,{gsl}($t6)
8: j 0x801315f8
 sb $t5,-0x8000($t3)
''')
    p3=put(f'''
 addu $v0,$v0,$a3
 lui $t9,{qh}
 bnez $s2,1f
 lw $t8,{ql}($t9)
 move $t8,$zero
1: nop
 subu $v0,$v0,$t8
 lhu $t1,0x36($s0)
 lhu $t2,0x3a($s0)
 nop
 subu $t1,$t1,$t2
 sll $t0,$s4,16
 sra $t0,$t0,16
 sll $t2,$t0,3
 sll $t0,$t0,2
 addu $t0,$t0,$t2
 addu $t1,$t1,$t0
 andi $t1,$t1,0xff
{row}
 andi $t4,$s1,0xffff
 addu $t3,$t3,$t4
 srl $t4,$s0,4
 andi $t4,$t4,63
 sll $t4,$t4,9
 addu $t3,$t3,$t4
 lui $t4,0x8019
 addu $t3,$t3,$t4
 lbu $t5,-0x8000($t3)
 sra $t6,$v1,1
 beqz $t5,2f
 andi $t5,$t5,2
 beqz $t5,2f
 addu $t8,$t8,$t6
 addu $v0,$v0,$t6
 subu $t8,$t8,$t6
 subu $t8,$t8,$t6
2: jr $ra
 sw $t8,{ql}($t9)
''')
    # 같은 프레임의 글자 올리기를 역순이 아닌 차례대로 실행(빈칸이 다음 글자를 덮지 않게)
    sv=pc[0]; pc[0]+=8; e[sv-BASE:sv-BASE+8]=b'\0'*8; svh,svl=hl(sv)
    lk=put(f'''
 lui $t3,{svh}
 lw $v0,0($a0)
 lw $t1,{svl}($t3)
 and $v1,$v0,$s3
 bne $v1,$t1,1f
 lw $t2,{svl+4}($t3)
 lw $t1,0($s2)
 lw $v0,0($t2)
 and $t1,$t1,$fp
 and $t4,$v0,$s3
 or $t1,$t1,$t4
 sw $t1,0($s2)
 and $v0,$v0,$fp
 or $v0,$v0,$t0
 sw $v0,0($t2)
 jr $ra
 sw $s2,{svl+4}($t3)
1: lw $t1,0($s2)
 and $v0,$v0,$fp
 and $t1,$t1,$fp
 or $t1,$t1,$v1
 sw $t1,0($s2)
 or $v0,$v0,$t0
 sw $v0,0($a0)
 sw $t0,{svl}($t3)
 jr $ra
 sw $s2,{svl+4}($t3)
''')
    for a,o in((0x8006e33c,0x3fc),(0x8006ed3c,0x28)):
        w(a,asm(f'''
 lui $a0,0x800a
 lw $a0,0x71e8($a0)
 lw $t0,0x18($sp)
 lw $a0,4($a0)
 lui $at,0x8012
 sw $s1,0x5318($at)
 jal {lk}
 addiu $a0,$a0,{o}
''',a)+b'\0'*40)
    HOOK4.update(p1=p1,p2=p2,p3=p3)
    print('해시 곱수',m,'글리프',hex(gp),len(G),'코드',hex(code),hex(pc[0]),'남음',END-pc[0])
    return e,pc[0]
if __name__=='__main__':
    e,_=patch(open(ROOT+'/work/orig/SLPS_031.95','rb').read()[0x800:])
    s=[c for c in '인류가 늘어난 인구를 우주로 이민시킨 지 반세기, 건담.그렇군,왔는가뵤퓨쥐쐈곯읊됐홋훌쐐뷁헉' if c in IX]
    im=np.zeros((4*18,40*16),np.uint8)
    for i,c in enumerate(s): g=glyph(c)*255; y,x=divmod(i,40); im[y*18+1:y*18+15,x*16+1:x*16+15]=g
    Image.fromarray(im).resize((1280,144),0).save(ROOT+'/work/s/glyph.png')
