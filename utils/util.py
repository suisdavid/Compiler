#useful functions
from __future__ import annotations

class Util:
    def __init__(self):
        self.regNum=15
        self.paramNum=6
        self.paramStart=12
        self.SIZE={"Vec":12,"Internal.Unit":0}
        self.OFFSETS={"Vec":[0,4,8],"Internal.Unit":[]}#structName(str) to list[int](field offsets)
        self.FIELDTYPES={"Vec":['i32','i32','ptr'],"Internal.Unit":[]}#structName(str) to list[int](field offsets)
                
        self.useregs=['t0','t1','t2','s0','s1','s2','s3','s4','s5','s6','s7','s8','s9','s10','s11']#a2-a7 are reserved for function params
        self.stack_offset_register='a0'
        self.memcpy_reserved='a1'
        self.tempregs=['t3','t4','t5','t6']
        self.regMap={"zero":0,"ra":1,"sp":2,"gp":3,"tp":4,"t0":5,"t1":6,"t2":7,"s0":8,"s1":9,"a0":10,"a1":11,"a2":12,"a3":13,"a4":14,"a5":15,"a6":16,"a7":17,"s2":18,"s3":19,"s4":20,"s5":21,"s6":22,"s7":23,"s8":24,"s9":25,"s10":26,"s11":27,"t3":28,"t4":29,"t5":30,"t6":31}
        self.tempid=0
        self.tempmap={}
        self.inlineMap={}

    def GenTempName(self)->int:#generate a temporary id as placeholder
        self.tempid+=1
        return self.tempid
    
    def RegisterTempMap(self,temp_id:int,op:str):
        self.tempmap[temp_id]=op
        
        
    def u32(self,x:int)->int:
        return x%(1<<32)
    
    def s32(self,x:int)->int:
        x%=(1<<32)
        return x if x<(1<<31) else (x-(1<<32))

    def div(self,x:int,y:int)->tuple[int,int]:#return quotient and remainder
        if x==0:
            return (0,0)
        quotient=abs(x)//abs(y)
        if (x<0 and y>0) or (x>0 and y<0):
            quotient=-quotient
        return quotient,x-y*quotient

    def prune1(self,s:str)->str:#one line
        return '    '+s.strip()+'\n'

    def inlinePrune(self,s:str)->str:
        lines=s.split('\n')
        t=''
        flag=0
        for i in range(len(lines)):
            lines[i]=lines[i].strip()
            if lines[i].startswith("#"):#use tempMap:
                temp_id=int(lines[i][1:])
                replacement=self.tempmap.get(temp_id)
                if replacement:
                    lines[i]=replacement
                else:
                    continue
            op=list(filter(lambda x: x!='', lines[i].replace(',',', ').replace("="," = ").split(' ')))
            if len(op)==0:
                continue
            for j in range(len(op)):
                if util.IsVar(op[j].replace(',','')):            
                    op[j]=op[j].replace("%","%inline$_")
                elif op[j]=='label':
                    op[j+1]=op[j+1].replace("%","%blockinline$_")   
            if op[0].endswith(":"):
                op[0]="blockinline$_"+op[0]
            elif op[0]=='ret':
                t+=f'    store {" ".join(op[1:-1])} {op[-1]}, ptr %inline_ans$\n'
                flag=1

            lines[i]=" ".join(op)
            if lines[i].endswith(":"):
                if flag==1:
                    t+=f'    br label %blockretinline$\n'+lines[i]+'\n'
                    flag=0
                else:
                    t+=(f'    br label %{lines[i][:-1]}\n' if (not 'entry' in lines[i] and not lines[i-1].startswith('br') and not lines[i-1]=='unreachable') else '')+lines[i]+'\n'
                flag=0
            elif flag==0:
                if lines[i].startswith("define") or lines[i].startswith("{") or lines[i].startswith("}"):
                    t+=lines[i]+'\n'
                else:
                    t+='    '+lines[i]+'\n'
        return t+f'    br label %blockretinline$\n'

    def prune(self,s:str)->str:
        lines=s.split('\n')
        t=''
        flag=0
        inlineId=0
        for i in range(len(lines)):
            lines[i]=lines[i].strip()
            if lines[i].startswith("#"):#use tempMap:
                temp_id=int(lines[i][1:])
                replacement=self.tempmap.get(temp_id)
                if replacement:
                    lines[i]=replacement
                else:
                    continue
            if lines[i].endswith(":"):
                t+=(f'    br label %{lines[i][:-1]}\n' if (not flag and not lines[i].startswith('entry') and not lines[i-1].startswith('br') and not lines[i-1]=='unreachable') else '')+lines[i]+'\n'
                flag=0
            elif lines[i].startswith("define") or lines[i].startswith("{") or lines[i].startswith("}"):
                t+=lines[i]+'\n'
            elif flag==0:
                op=list(filter(lambda x: x!='', lines[i].replace(',',' ').replace("="," = ").replace(" x ","x").split(' ')))
                if len(op)==0:
                    continue
                if op[0]=='call' and op[2][1:-1] in self.inlineMap: #void call
                    inlineId+=1
                    funcblock=self.inlineMap[op[2][1:-1]]
                    t+=f'    %inline_ans{inlineId} = alloca %Internal.Unit\n    br label %blockinline{inlineId}_entry\n'
                    funcblock=funcblock.replace('$',str(inlineId))
                    cnt=0
                    for j in range(4,len(op),2):
                        cnt+=1
                        for suffix in [" ",',',"\n"]:
                            funcblock=funcblock.replace(f"%inline{inlineId}_param{cnt}{suffix}",op[j]+suffix)
                    t+=funcblock+f'blockretinline{inlineId}:\n'
                elif op[0].startswith("%") and op[2]=='call' and op[4][1:-1] in self.inlineMap:#non-void call
                    inlineId+=1
                    funcblock=self.inlineMap[op[4][1:-1]]
                    t+=f'    %inline_ans{inlineId} = alloca {util.FixAllocType(op[3])}\n    br label %blockinline{inlineId}_entry\n'
                    funcblock=funcblock.replace('$',str(inlineId))
                    cnt=0
                    for j in range(6,len(op),2):
                        cnt+=1
                        for suffix in [" ",',',"\n"]:
                            funcblock=funcblock.replace(f"%inline{inlineId}_param{cnt}{suffix}",op[j]+suffix)
                    t+=funcblock+f'blockretinline{inlineId}:\n'
                    t+=f'    {op[0]} = load {util.FixAllocType(op[3])}, ptr %inline_ans{inlineId}\n'
                else:
                    t+='    '+lines[i]+'\n'
                    if lines[i].startswith('ret'):
                        flag=1
        return t

    def FixAllocType(self,type:str)->str:
        if type.endswith("]"):
            idx=type.index('x')
            return type[:idx]+' x '+self.FixAllocType(type[idx+1:-1])+']'
        else:
            return type

    def GetIRType(self,type:str)->str:#replace all &mut with &
        return type.replace('&mut','&')

    def GetArrayInfo(self,type:str)->tuple[str,int]:#array innerType and length
        if ';' in type:
            idx=len(type)-1
            while type[idx]!=';':
                idx-=1
            return self.GetIRType(type[1:idx]),int(type[idx+1:-1])
        else:
            idx=type.index('x')
            return self.GetIRType(type[idx+1:-1]),int(type[1:idx])

    def GetAllocSize(self,type:str)->int:#everything is multiple of 4, easy to store in RISC_V
        if type.startswith("&") or type.startswith("Box<"):
            return 4
        elif type.startswith("Vec<"):
            return 12
        elif type in ["i32","u32","isize","usize","bool"]:
            return 4
        elif type=='^' or type=='()':
            return 0

        elif type.startswith("["):
            innerType,length=self.GetArrayInfo(type)
            return length*self.GetAllocSize(innerType)
        else:
            return self.SIZE[type]

    def GetIRAllocSize(self,type:str)->int:#everything is multiple of 4, easy to store in RISC_V
        type = type.strip()
        if type in ["ptr","i32","i1"]:
            return 4
        elif type=='()':
            return 0
        elif type.startswith("["):
            innerType,length=self.GetArrayInfo(type)
            return length*self.GetIRAllocSize(innerType)
        else:
            return self.SIZE[type[1:]]#without %
        
    def GetFieldOffset(self,type:str,field_idx:int)->int:
        return self.OFFSETS[type[1:]][field_idx]#without %
    
    def GetAllocType(self,type:str)->str:
        if type.startswith("&") or type.startswith("Box<"):
            return "ptr"
        elif type.startswith("Vec<"):
            return "%Vec"
        elif type=="()":
            return "%Internal.Unit"
        elif type in ["i32","u32","isize","usize"]:
            return "i32"
        elif type=="bool":
            return "i1"
        elif type=='^':
            return type
        elif type.startswith("["):
            innerType,length=self.GetArrayInfo(type)
            return f"[{length} x {self.GetAllocType(innerType)}]"
        else:#struct
            return "%"+type

    def RegStorable(self,type:str)->bool:
        return self.GetIRAllocSize(type)<=4

    def IsVar(self,name:str)->bool:
        return name.startswith("%temp") or name.startswith("%var") or name.startswith("%param") or name.startswith("%prm") or name.startswith("%inline")

    def Get2Log(self,x:int)->int:
        for i in range(32):
            if (1<<i)==x:
                return i
        return -1
    
util=Util()