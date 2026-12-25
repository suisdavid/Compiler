from __future__ import annotations
from dataclasses import dataclass,field
from codegen.model import *
from utils.util import util
import sys
sys.setrecursionlimit(100000)

#next update: free variables when they're no longer used
class Generator:
    class Allocator: #for register allocating
        def __init__(self):
            self.segOfUse=[set() for _ in range(32)]
            self.stk_offset=0
            self.rbp_offset=8#for rbp_addr and ret_addr
            self.useParam=0
            self.varpos={}#varName to position(Position)

        def addUnit(self,varName:str):
            self.varpos[varName]=Position(reg=False,id=0,const=True)
        
        def allocate(self,varName:str,varSize:int=4,is_param:bool=False)->Position:
            if not varName.startswith("%"): #immediate number
                if varName=='true' or varName=='True':
                    return Position(reg=False,id=1,const=True)
                elif varName=='false' or varName=='False':
                    return Position(reg=False,id=0,const=True)
                elif varName=='zeroinitializer':
                    return Position(reg=False,id=0,const=True)
                else:
                    return Position(reg=False,id=int(varName),const=True)

            pos=self.varpos.get(varName)
            if pos:
                return pos
            else:#do not allocate registers for local variables in Allocator. It is done in Optimize
                if is_param==True:
                    self.rbp_offset+=varSize
                    self.varpos[varName]=Position(reg=False,id=-(self.rbp_offset-varSize))#<0 indicates rbp offset
                else:
                    self.stk_offset+=varSize
                    self.varpos[varName]=Position(reg=False,id=self.stk_offset-varSize)#>=0 indicates rsp offset
                return self.varpos[varName]
            
        def free(self,varName:str):
            pos=self.varpos.get(varName)
            if pos and pos.reg:
                self.in_use[pos.id]=0

        def check_free(self):#check whether some registers can be freed
            pass

    def __init__(self,functions:list[FunctionDescriptions],output_path:str):
        self.functions=functions
        self.reservedFunctionName=["main","print_i32","println_i32","get_i32","__rx_alloc"]
        self.functions.append(FunctionDescriptions(identifier="print_i32",param_types=["i32"],param_num=1,ret_size=0,block=[]))
        self.functions.append(FunctionDescriptions(identifier="println_i32",param_types=["i32"],param_num=1,ret_size=0,block=[]))
        self.functions.append(FunctionDescriptions(identifier="get_i32",param_types=[],param_num=0,ret_size=4,block=[]))
        self.functions.append(FunctionDescriptions(identifier="__rx_alloc",param_types=["i32","i32"],param_num=2,ret_size=4,block=[]))
        self.output=output_path
        self.varSize={}#varname to Size
        self.varType={}#varname to Type(IR-based)
        self.functionAllocators={}#function name to allocator
        self.callOffset={}#offset needed for passing parameters
        self.gen=[]

        self.arithmeticOps=['add','sub','mul','and','or','xor','shl','lshr','ashr','sdiv','udiv','srem','urem']
    def Emit(self,opcode:int,rd:int,r1:int,r2:int=0,label:str=None):
        if opcode==Opcode.LUI:
            r1%=(1<<20)
        self.asm.append(Op(opcode=opcode,rd=rd,r1=r1,r2=r2,label=label))

    def GetStackOffset(self,offset:int,sp:bool=True)->tuple[int,int]:#non-negative offset to rsp/rbp, returns (rs1,imm)
        r0=util.regMap['sp'] if sp else util.regMap['gp']
        if offset<2048:
            return r0,offset
        r1=util.regMap[util.tempregs[3]] 
        if offset%4096>=2048:
            self.Emit(Opcode.LUI,r1,(offset>>12)+1)
            offset=offset%4096-4096
        else:
            self.Emit(Opcode.LUI,r1,offset>>12)
            offset%=4096
        self.Emit(Opcode.ADD,r1,r1,r0)
        return r1,offset


    def LoadConst(self,offset:int,available:int=0)->int:#load offset into the available temp register
        rd=util.regMap[util.tempregs[available]] 
        offset=util.s32(offset)
        if offset>=-2048 and offset<2048:
            self.Emit(Opcode.ADDI,rd,0,offset)
            return rd
        if offset>=0:
            if offset%4096>=2048:
                self.Emit(Opcode.LUI,rd,(offset>>12)+1)
                offset=offset%4096-4096
            else:
                self.Emit(Opcode.LUI,rd,offset>>12)
                offset%=4096
        else:
            offset=-offset
            if offset%4096>2048:
                self.Emit(Opcode.LUI,rd,-((offset>>12)+1))
                offset=4096-offset%4096
            else:
                self.Emit(Opcode.LUI,rd,-(offset>>12))
                offset=-(offset%4096)
        self.Emit(Opcode.ADDI,rd,rd,offset)
        return rd


    def Load(self,pos:Position,r1:int):#Load four bytes from r1(addr) into po
        if pos.reg:
            self.Emit(Opcode.LW,pos.id,r1,0)
        else:
            tp=util.regMap[util.tempregs[2]] 
            self.Emit(Opcode.LW,tp,r1,0)
            r2,imm=self.GetStackOffset(pos.id,True) if pos.id>=0 else self.GetStackOffset(-pos.id,False)
            self.Emit(Opcode.SW,tp,r2,imm)
    
    def Store(self,pos:Position,r1:int):#Load four bytes from pos into r1(addr)
        if pos.const:
            self.Emit(Opcode.SW,self.LoadConst(pos.id),r1,0)
        elif pos.reg:
            self.Emit(Opcode.SW,pos.id,r1,0)
        else:
            r2,imm=self.GetStackOffset(pos.id,True) if pos.id>=0 else self.GetStackOffset(-pos.id,False)
            tp=util.regMap[util.tempregs[2]] 
            self.Emit(Opcode.LW,tp,r2,imm)
            self.Emit(Opcode.SW,tp,r1,0)


    def LoadStackOffset(self,offset:int,available:int=0,sp:bool=True):#load sp/gp+offset into the available temp register
        rd=util.regMap[util.tempregs[available]] 
        r0=util.regMap['sp'] if sp else util.regMap['gp']
        if offset<2048 and offset>=-2048:
            self.Emit(Opcode.ADDI,rd,r0,offset)
        else:
            self.LoadConst(offset,available)
            self.Emit(Opcode.ADD,rd,r0,rd)
        
        
    def Add(self,rd:int,offset:int=0):#rd+=offset
        if offset==0:
            return
        if offset>=-2048 and offset<2048:
            self.Emit(Opcode.ADDI,rd,rd,offset)
        else:
            self.Emit(Opcode.ADD,rd,rd,self.LoadConst(offset))

    def PutInReg(self,pos:Position,available:int=0,force:bool=False)->int:#return temp register id,available is the  provided temp register id,force means must put into the provided temp reg
        rd=util.regMap[util.tempregs[available]]
        if pos.const:#const but not in size limit
            self.LoadConst(pos.id,available)
            return rd
        if pos.reg:
            if force:
                self.Emit(Opcode.ADDI,rd,pos.id,0)
                return rd
            else:
                return pos.id
        r1,imm=self.GetStackOffset(pos.id) if pos.id>=0 else self.GetStackOffset(-pos.id,False)
        self.Emit(Opcode.LW,rd,r1,imm)#load i32
        return rd

           
    def ArithmeticEmit(self,opcode:int,rd:Position,r1:int,r2:int=0):#automatic writes to the store position of rd
        if rd.reg:
            self.Emit(opcode,rd.id,r1,r2)
        else:
            r0=util.regMap[util.tempregs[0]]
            self.Emit(opcode,r0,r1,r2)
            r1,imm=self.GetStackOffset(rd.id,True) if rd.id>=0 else self.GetStackOffset(-rd.id,False)
            self.Emit(Opcode.SW,r0,r1,imm)#store i32

    def Mov(self,new_pos:Position,prev_pos:Position):#Mov four bytes from prev_pos to new_pos
        self.ArithmeticEmit(Opcode.ADDI,new_pos,self.PutInReg(prev_pos),0)

    def Call(self,instructionId:int,caller:FunctionDescriptions,callee:str,paramList:list[tuple[int,str]],retval:str=None,retsize:int=0):
        #step 1: put in_use local and param registers into stack
        conflict=[]
        caller_allocator=self.functionAllocators[caller.identifier]
        callee_allocator=self.functionAllocators[callee]
        sp=util.regMap['sp']
        gp=util.regMap['gp']
        ra=util.regMap['ra']
        a0=util.regMap['a0']
        for i in range(32):
            while len(caller_allocator.segOfUse[i])>0 and min(caller_allocator.segOfUse[i])[1]<instructionId:
                caller_allocator.segOfUse[i].discard(min(caller_allocator.segOfUse[i]))
            if len(caller_allocator.segOfUse[i])>0:
                x=min(caller_allocator.segOfUse[i])
                if (x[0]<instructionId and x[1]>instructionId) or (x[1]==instructionId and i>=util.paramStart and i<util.paramStart+callee_allocator.useParam):#will be covered
                    conflict.append(i)
                    self.Emit(Opcode.SW,i,sp,len(conflict)*(-4))
        offset=len(conflict)*4+self.callOffset[callee]
        self.Add(sp,-offset)
        self.Emit(Opcode.SW,gp,sp,-8)#store previous rbp

        #step 2: put params into param registers or stack
        for i in range(len(paramList)):
            size,name=paramList[i]
            prev_pos=caller_allocator.allocate(name)
            new_pos=callee_allocator.varpos.get(f"%param{i+1}")
            if new_pos.reg==False:#updated rsp effect
                new_pos=Position(reg=False,id=-new_pos.id-8)
            if prev_pos.reg==False and prev_pos.const==False and prev_pos.id>=0:#updated rsp effect
                prev_pos=Position(reg=False,id=prev_pos.id+offset)
            elif prev_pos.reg and prev_pos.id in conflict:#retrieve from stack
                prev_pos=Position(reg=False,id=offset-4*(conflict.index(prev_pos.id)+1))

            if size==0:
                continue
            elif size==4:
                self.Mov(new_pos,prev_pos)
            else:
                self.LoadStackOffset(prev_pos.id,0,True) if prev_pos.id>=0 else self.LoadStackOffset(-prev_pos.id,0,False)
                self.LoadStackOffset(new_pos.id,1)
                self.LoadConst(size,2)
                self.Emit(Opcode.JAL,util.regMap['t6'],0,0,"internal.memcpy")

        #step 3: update rbp and call(ra is pushed into stack at the beginning of the callee function so that pc is not needed)
        self.Emit(Opcode.ADDI,gp,sp,-8)#update rbp
        self.Emit(Opcode.JAL,ra,0,0,f'{callee}.real_entry')

        #rsp -= 8+final_stk_offset at the beginning of the callee function, and returned to the -offset at the end of the callee function
        #step 4: return to original status(rbp is recovered at the end of the callee function)
        self.Add(sp,offset)
        for i in range(len(conflict)):
            self.Emit(Opcode.LW,conflict[i],sp,(i+1)*(-4))

        #step 5: pass retval
        if retval:
            if retsize==0:
                caller_allocator.addUnit(retval)
                return
            pos=caller_allocator.allocate(retval,retsize)
            if retsize==4:#passed with a0
                self.Mov(pos,Position(reg=True,id=a0))
            else: #passed with stack
                self.LoadStackOffset(pos.id,1,True)#must be allocated on stack
                self.LoadStackOffset(-offset,0,True)
                self.LoadConst(retsize,2)
                self.Emit(Opcode.JAL,util.regMap['t6'],0,0,"internal.memcpy")

            
            




    
    #function calling paradigm: ra store pc next,push stack addr into stack register, rsp-=offset; store used registers and params in reserved registers/ stack; jmp; retrieve stack addr
    def Register(self,function:FunctionDescriptions):
        #allocate params
        freeParamRegs=[0]*util.paramNum
        allocator=self.Allocator()
        if function.ret_size>4:
            allocator.allocate(f"%param0",function.ret_size,True)#retval
        for i in range(function.param_num):
            size=util.GetIRAllocSize(function.param_types[i])
            if size<=4 and 0 in freeParamRegs:
                idx=freeParamRegs.index(0)
                allocator.varpos[f"%param{i+1}"]=Position(reg=True,id=util.paramStart+idx)
                allocator.useParam+=1
                freeParamRegs[idx]=1
            else:
                allocator.allocate(f"%param{i+1}",size,True)
                                  
        self.functionAllocators[function.identifier]=allocator
        self.callOffset[function.identifier]=allocator.rbp_offset


    def SROA(self):
        roots={}#alloca ptr name -> alloca type(only store the types that we'd like to split)
        fields={}#ptr(generated by GEP) name -> (base ptr, offset)
        values={}#struct SSA loaded from ptr
        fa={}#union set
        discards={}#cannot split
        def CanSplit(type:str)->bool:
            if not type.startswith("%") or type=="%Vec":
                return False 
            size=util.GetAllocSize(type[1:])
            if size<4 or size>24:
                return False
            for each in util.FIELDTYPES[type[1:]]:
                if each not in ['i32','i1','ptr']:
                    return False
            return True
        def Find(name:str)->str|None: #union set find
            if name not in fa:
                return None
            x=fa[name]
            if x==name:
                return x
            fa[name]=Find(x)
            return fa[name]
        def Part(name:str,id:int)->str:
            return f'{name}.part{id}'
                
        for op in self.ops:
            if op[0].startswith("%"):
                name=op[0]
                opcode=op[2]
                if opcode=='alloca':
                    structType=op[3]
                    if CanSplit(structType):
                        roots[name]=structType
                        fa[name]=name
                elif opcode=='getelementptr':
                    base,offset=op[5],op[-1]
                    if offset.startswith("%"):#dynamic GEP
                        discards[Find(base)]=1
                    elif base in roots:
                        fields[name]=(base,int(offset))
                        fa[name]=Find(base) 
                elif opcode=='load':
                    structType,base=op[3],op[5]
                    if base in roots:
                        values[name]=structType
                        fa[name]=Find(base)
                elif opcode=='call':
                    for i in range(6,len(op),2):
                        if op[i] in roots or op[i] in values:#pass a struct addr or a struct
                            discards[Find(op[i])]=1

            elif op[0]=='ret':
                name=op[2]
                if name in roots or name in values:#ret a struct or a struct addr
                    discards[Find(name)]=1
            elif op[0]=='store':
                name,base=op[2],op[4]
                if name in roots:#store a struct addr directly into another ptr
                    discards[Find(name)]=1
                elif name in values:
                    if base in roots:
                        u,v=Find(name),Find(base)
                        fa[u]=v
                        if u in discards:
                            discards[v]=1
                    else:
                        discards[Find(name)]=1
                elif base in roots:
                    discards[Find(base)]=1

                
            elif op[0]=='call':
                for i in range(4,len(op),2):
                    if op[i] in roots or op[i] in values:#pass a struct addr or a struct
                        discards[Find(op[i])]=1
        newops=[]
        replace={}
        for op in self.ops:
            for i in range(len(op)):
                while util.IsVar(op[i]) and op[i] in replace:
                    op[i]=replace[op[i]]
            newops.append(op.copy())
            if op[0].startswith("%"):
                name=op[0]
                opcode=op[2]
                if opcode=='alloca':
                    if name in roots and Find(name) not in discards:
                        newops.pop()
                        size=util.GetAllocSize(op[3][1:])
                        for i in range(size//4):
                            newops.append([Part(name,i),"=","alloca","i32"])
                elif opcode=='getelementptr':
                    if name in fields and Find(name) not in discards:
                        newops.pop()
                        base,offset=op[5],int(op[-1])
                        replace[name]=Part(base,offset)
                elif opcode=='load':
                    structType,base=op[3],op[5]
                    if name in values and Find(name) not in discards:
                        newops.pop()
                        base,size=op[5],util.GetAllocSize(op[3][1:])
                        for i in range(size//4):
                            newops.append([Part(name,i),"=","load","i32","ptr",Part(base,i)])
            elif op[0]=='store':
                name,base=op[2],op[4]
                if name in fields and Find(name) not in discards:#store struct field addr into another ptr
                    newops.pop()
                    newops.append(["store","ptr",Part(name,i),"ptr",base])
                elif name in values and Find(name) not in discards:
                    newops.pop()
                    size=util.GetAllocSize(op[1][1:])
                    for i in range(size//4):
                        newops.append(["store","i32",Part(name,i),"ptr",Part(base,i)])

        self.ops=newops


    def SCCP(self,bcnt:int):
        self.ssa_is_const={}#map the ssa name to const value(i32/i1)
        memory=[{} for _ in range(bcnt)]#map the value of a slot to OVERDEFINED/const(Memory)
        def getConst(varname:str)->tuple[bool,int]:
            if varname.startswith("%"):
                if self.ssa_is_const.get(varname)==None:
                    return (False,0)
                else:
                    return (True,self.ssa_is_const[varname])
            else:
                if varname in ['true','True','false','False','zeroinitializer']:
                    return (True,varname in ['true','True'])
                else:
                    return (True,int(varname))
        lst_memory_flag=1
        while True:
            flag=0
            memory_flag=0
            for i in range(bcnt):
                discards=[]
                new_memory={}
                #initialize new_memory
                for pred in self.predB[i]:
                    pred_memory=memory[pred]
                    for each in pred_memory:
                        memory_object=pred_memory[each]
                        if each in new_memory:
                            new_memory[each].union(memory_object)
                        else:
                            new_memory[each]=Memory(memory_object.overdefined,memory_object.value,memory_object.dead)
                for blockop in sorted(self.block_op[i]):
                    op=blockop.op
                    if op[0].startswith("%"):
                        varname=op[0]
                        opcode=op[2]
                        if opcode in self.arithmeticOps or opcode=='icmp':#i32
                            r1=getConst(op[5]) if opcode=='icmp' else getConst(op[4])
                            r2=getConst(op[6]) if opcode=='icmp' else getConst(op[5])
                            if opcode=='icmp':
                                opcode=op[3]
                            ans=0
                            flg=0
                            if r1[0] and r2[0]:
                                if opcode=='add':
                                    ans=util.s32(r1[1]+r2[1])
                                elif opcode=='and':
                                    ans=util.s32(util.u32(r1[1])&util.u32(r2[1]))
                                elif opcode=='or':
                                    ans=util.s32(util.u32(r1[1])|util.u32(r2[1]))
                                elif opcode=='xor':
                                    ans=util.s32(util.u32(r1[1])^util.u32(r2[1]))
                                elif opcode=='sub':
                                    ans=util.s32(r1[1]-r2[1])
                                elif opcode=='shl':
                                    ans=util.s32(util.u32(r1[1])<<(r2[1]%32))
                                elif opcode=='lshr':
                                    ans=util.s32((util.u32(r1[1])>>(r2[1]%32)))
                                elif opcode=='ashr':
                                    ans=util.s32(r1[1])>>(r2[1]%32)
                                elif opcode=='mul':
                                    ans=util.s32(r1[1]*r2[1])
                                elif opcode=='sdiv':
                                    ans=util.div(r1[1],r2[1])[0]
                                elif opcode=='udiv':
                                    ans=util.s32(util.u32(r1[1])//util.u32(r2[1]))
                                elif opcode=='srem':
                                    ans=util.div(r1[1],r2[1])[1]
                                elif opcode=='urem':
                                    ans=util.s32(util.u32(r1[1])%util.u32(r2[1]))
                                elif opcode=='sgt':
                                    ans=(r1[1]>r2[1])
                                elif opcode=='slt':
                                    ans=(r1[1]<r2[1])
                                elif opcode=='sge':
                                    ans=(r1[1]>=r2[1])
                                elif opcode=='sle':
                                    ans=(r1[1]<=r2[1])
                                elif opcode=='ugt':
                                    ans=(util.u32(r1[1])>util.u32(r2[1]))
                                elif opcode=='ult':
                                    ans=(util.u32(r1[1])<util.u32(r2[1])) 
                                elif opcode=='uge':
                                    ans=(util.u32(r1[1])>=util.u32(r2[1]))
                                elif opcode=='ule':
                                    ans=(util.u32(r1[1])<=util.u32(r2[1]))
                                elif opcode=="eq":
                                    ans=(r1[1]==r2[1])
                                elif opcode=="ne":
                                    ans=(r1[1]!=r2[1])
                                flg=1
                            elif opcode in ['mul','and'] and ((r1[0] and r1[1]==0) or (r2[0] and r2[1]==0)):#special case
                                ans=0
                                flg=1
                            elif opcode in ['shl','lshr','ashr','sdiv','udiv','srem','urem'] and (r1[0] and r1[1]==0):
                                ans=0
                                flg=1

                            if flg==1:
                                self.ssa_is_const[varname]=ans
                                discards.append(blockop)

                        elif opcode=='zext':
                            r1=getConst(op[4])
                            if r1[0]:
                                self.ssa_is_const[varname]=r1[1]
                                discards.append(blockop)

                        elif opcode=='alloca':#slot
                            alloc_type=op[3]
                            new_memory[varname]=Memory(overdefined=True,value=0,dead=(alloc_type not in ['i32','i1','%Internal.Unit'] or varname in self.alloca_used_in_other_ops))
                        
                        elif opcode=='load':
                            base=op[5]
                            memo=new_memory.get(base)
                            if lst_memory_flag==0 and memo!=None and memo.dead==False and memo.overdefined==False:
                                self.ssa_is_const[varname]=memo.value
                                discards.append(blockop)
                    elif op[0]=='store':
                        value=getConst(op[2])
                        base=op[4]
                        if base in new_memory and new_memory[base].dead==False:
                            if value[0]:
                                new_memory[base]=Memory(overdefined=False,value=value[1])
                            else:
                                new_memory[base]=Memory(overdefined=True)

                if new_memory!=memory[i]:
                    memory_flag=1
                    memory[i]=new_memory
                if len(discards):
                    flag=1
                    for each in discards:
                        self.block_op[i].discard(each)
                    discards=[]
            if flag==0 and lst_memory_flag==0:
                break
            lst_memory_flag=memory_flag

                    
        #substitution: replace all vars that are self.ssa_is_const with constant
        self.ops=[]
        for i in range(bcnt):
            for blockop in sorted(self.block_op[i]):
                op=blockop.op
                for j in range(len(op)):
                    if util.IsVar(op[j]) and op[j] in self.ssa_is_const:
                        if op[0]=='br':
                            val=self.ssa_is_const[op[j]]
                            if val==0:
                                op=['br','label',op[6]]
                            else:
                                op=['br','label',op[4]]
                            break
                        else:
                            op[j]=str(self.ssa_is_const[op[j]])
                blockop.op=op
                self.ops.append(op.copy())

    def LICM(self,bcnt:int):
        #calculate defBlock and build CFG
        defBlock=[-1 for _ in range(self.paramNum)]
        self.sucB=[set() for _ in range(bcnt)]
        self.predB=[set() for _ in range(bcnt)]
        vecs=set() #all local vecs
        vec_field={} #the Vec that a field belongs to
        vec_data=set()
        bcnt=0
        for op in self.ops:
            if op[0].endswith(":"):
                bcnt+=1
            elif op[0]=='br':
                for j in range(len(op)):
                    if op[j]=='label':
                        bid=self.bname2id[op[j+1][1:]]
                        self.sucB[bcnt-1].add(bid)
                        self.predB[bid].add(bcnt-1)
            elif op[0].startswith("%"):
                self.varId[op[0]]=self.varCnt
                defBlock.append(bcnt-1)
                type=op[3]
                if op[2]=='icmp':
                    type=op[4]
                elif op[2]=='getelementptr':
                    type='ptr'
                    if op[3]=='%Vec' and len(op)==10:
                        vec_field[op[0]]=op[5]
                        if int(op[-1])==2:#data field
                            vec_data.add(op[0])

                elif op[2]=='extractvalue' or op[2]=='zext':#only Vec uses extractvalue!
                    type='i32'
                elif op[2]=='freeze':
                    type='%Internal.Unit'
                elif op[2]=='alloca' and op[3]=='%Vec':
                    vecs.add(op[0])
                self.varStorable.append(util.RegStorable(type))
                self.varName.append(op[0])
                self.varCnt+=1

        #vec info gather
        vec_private=vecs.copy() #vecs without address escape
        vec_writes=[set() for _ in range(bcnt)]
        vec_initialized={v:0 for v in vecs}
        call_blocks=set()
        bcnt=0
        for op in self.ops:
            if op[0].endswith(":"):
                bcnt+=1
            elif op[0].startswith("%"):
                if op[2]=='call':
                    for i in range(6,len(op),2):
                        if op[i-1]=='ptr' and op[i] in vec_private:
                            vec_private.discard(op[i])
                    call_blocks.add(bcnt-1)
            elif op[0]=='call':
                for i in range(4,len(op),2):
                    if op[i-1]=='ptr' and op[i] in vec_private:
                        vec_private.discard(op[i])
                call_blocks.add(bcnt-1)
            elif op[0]=='ret' and op[1]=='ptr' and op[2] in vec_private:
                vec_private.discard(op[2])
            elif op[0]=='store':
                if op[1]=='%Vec' and op[4] in vec_private:
                    vec_writes[bcnt-1].add(op[4])
                    vec_initialized[op[4]]|=(1<<(bcnt-1))
                elif op[1]=='ptr':
                    if op[2] in vec_private:
                        vec_private.discard(op[2])
                    if op[2] in vec_data:
                        vec_private.discard(vec_field[op[2]])
                    if op[4] in vec_data:
                        vec_writes[bcnt-1].add(vec_field[op[4]])


        reachable=1
        stack=[0]
        while len(stack)>0:
            u=stack.pop()
            for v in self.sucB[u]:
                if (reachable&(1<<v))==0:
                    reachable|=(1<<v)
                    stack.append(v)
        dom=[reachable for _ in range(bcnt)]# use bitset to express domination relation
        dom[0]=1
        #DOM and backedges
        while True:
            flag=0
            for i in range(1,bcnt):
                if (reachable&(1<<i))==0:
                    continue
                t=-1
                for j in self.predB[i]:
                    if (reachable&(1<<j))==0:
                        continue
                    t=(t&dom[j]) if t!=-1 else dom[j]
                t=(t|(1<<i)) if t!=-1 else (1<<i)
                if dom[i]!=t:
                    flag=1
                    dom[i]=t
            if flag==0:
                break
        backedges=[]
        for u in range(bcnt):
            for h in self.sucB[u]:
                if (dom[u]&(1<<h))!=0:
                    backedges.append((u,h))
        def preDFS(u:int,h:int):
            if u==h:
                return
            for v in self.predB[u]:
                if v not in self.vis:
                    self.vis.add(v)
                    preDFS(v,h)    
                    
        #calculate natural cycles and headers and preheaders for LICM
        loops=[set() for _ in range(bcnt)]
        headers=set()
        preheader=[-1 for _ in range(bcnt)]
        for u,h in backedges:
            headers.add(h)
            self.vis={u}
            preDFS(u,h)
            loops[h]=loops[h].union(self.vis)
        headers=list(headers)
        for header in headers:
            outside=self.predB[header].difference(loops[header])#the predecessor blocks of header outside its loop
            if len(outside)==1:
                x=min(outside)
                if self.sucB[x]=={header}:
                    preheader[header]=x
        headers=[each for each in headers if preheader[each]!=-1]
        headers.sort(key=lambda each:len(loops[each]))
        def canMove(header:int,op:list[str],stable:set[int])->bool:
            if not op[0].startswith("%"):
                return False
            opcode=op[2]
            if opcode in ['add','sub','mul','and','or','xor','shl','lshr','ashr','icmp']:
                r1,r2=(op[4],op[5]) if opcode!='icmp' else (op[5],op[6])
                if (not r1.startswith("%") or defBlock[self.varId[r1]] not in loops[header]) and (not r2.startswith("%") or defBlock[self.varId[r2]] not in loops[header]):
                    return True
            elif opcode in ['zext','extractvalue']:
                r1=op[4]
                if not r1.startswith("%") or defBlock[self.varId[r1]] not in loops[header]:
                    return True
            elif opcode=='getelementptr':
                r1,r2=op[5],op[-1]
                if (not r1.startswith("%") or defBlock[self.varId[r1]] not in loops[header]) and (not r2.startswith("%") or defBlock[self.varId[r2]] not in loops[header]):
                    return True
            elif opcode=='load':
                addr=op[5]
                if op[3]!='ptr' or addr not in vec_data:
                    return False
                vec_name=vec_field[addr]
                p=preheader[header]
                if vec_name not in stable or (vec_initialized[vec_name]&dom[p])==0:#not stable vec or not initialized before p
                    return False
                d=defBlock[self.varId[addr]]#the addr is defined before preheader
                return (dom[p]&(1<<d))!=0

            return False

        #LICM core
        for header in headers:
            if loops[header]&call_blocks:#skip loops with calls
                continue
            #calculate stable vecs in each loop
            stable=vec_private.copy()
            for inloop_block in loops[header]:
                stable=stable.difference(vec_writes[inloop_block])
            while True:
                flag=0
                for inloop_block in loops[header]:
                    discards=[]
                    for blockop in sorted(self.block_op[inloop_block]):
                        op=blockop.op
                        if canMove(header,op,stable):
                            final_op=max(self.block_op[preheader[header]])
                            self.block_op[preheader[header]].discard(final_op)
                            self.block_op[preheader[header]].add(BlockOp(final_op.id,blockop.op))
                            self.block_op[preheader[header]].add(BlockOp(final_op.id+1,final_op.op))                
                            discards.append(blockop)
                    if len(discards)>0:
                        flag=1
                        for blockop in discards:
                            self.block_op[inloop_block].discard(blockop)
                            name=blockop.op[0]
                            defBlock[self.varId[name]]=preheader[header]#now defined in preheader
                        
                if flag==0:
                    break
        self.ops=[]
        for i in range(bcnt):
            for blockop in sorted(self.block_op[i]):
                self.ops.append(blockop.op)

        ##CSE
        seen={}
        alias={}
        slots={}#the SSA value that a ptr stores
        newops=[]
        for op in self.ops:
            for i in range(len(op)):
                while util.IsVar(op[i]) and op[i] in alias:
                    op[i]=alias[op[i]]
            newops.append(op)
            if op[0].startswith("%"):
                if op[2]=='load':
                    if op[5] in slots:
                        alias[op[0]]=slots[op[5]]
                        newops.pop()
                elif op[2] not in ['alloca','call']:
                    key=" ".join(op[2:])
                    if key in seen:
                        alias[op[0]]=seen[key]
                        newops.pop()
                    else:
                        seen[key]=op[0]
            elif op[0]=='store' and op[4] in self.weak_isalloca and op[4] not in self.alloca_used_in_other_ops:
                slots[op[4]]=op[2]
            elif op[0].endswith(":"):#new block,empty seen
                seen={}
                slots={}
        self.ops=newops

                
                

    def Optimize(self,allocator:Allocator,block:list[str]):
        self.ops=[]
        for i in range(len(block)):
            op=list(filter(lambda x: x!='', block[i].replace(',',' ').replace("="," = ").replace(" x ","x").split(' ')))#replace(" x ","x") is for handling array types
            if len(op)==0:
                continue
            self.ops.append(op)
        
        self.SROA()
        ###alloca optimization(need further polishing)
        isalloca={}
        self.weak_isalloca={}
        storeName={}
        stored={}
        self.alloca_used_in_other_ops={}
        self.bname2id={}
        bcnt=0
        icnt=0
        l=0
        self.block_op=[]#list of set of blockops
        for op in self.ops:
            if op[0].startswith("%") or op[0] in ['store','call','ret','br']: #useful instruction
                if op[0].startswith("%") and op[2]=='alloca':
                    self.weak_isalloca[op[0]]=1
                    if util.RegStorable(op[3]):
                        isalloca[op[0]]=1
                elif op[0]=='store':
                    base=op[4]
                    if not stored.get(base):
                        stored[base]=1
                        storeName[base]=op[2]
                    else:
                        stored[base]+=1
            for each in op:
                if util.IsVar(each) and self.weak_isalloca.get(each):
                    if not ((op[0].startswith("%") and op[0]!=each and op[2]=='load') or (op[0]=='store' and op[2]!=each) or (op[0]==each and op[2]=='alloca')):
                        self.alloca_used_in_other_ops[each]=1

        newops=[]
        replace={}
        for op in self.ops:
            newops.append(op.copy())
            if op[0].startswith("%"):
                if op[2]=='alloca' and self.weak_isalloca.get(op[0]) and op[0] not in self.alloca_used_in_other_ops and stored.get(op[0])==1:
                    newops.pop()
                elif op[2]=='load':
                    base=op[5]
                    if self.weak_isalloca.get(base) and base not in self.alloca_used_in_other_ops and stored.get(base)==1:
                        value=storeName[base]
                        replace[op[0]]=replace.get(value,value)
                        newops.pop()

            elif op[0]=='store':
                base=op[4]
                if self.weak_isalloca.get(base) and base not in self.alloca_used_in_other_ops and stored.get(base)==1:#alloca used only once, replace
                    newops.pop()
        self.ops=[]
        for i in range(len(newops)):
            op=newops[i]
            for j in range(len(op)):
                if op[j] in replace:
                    op[j]=replace[op[j]]
            self.ops.append(op.copy())
            if op[0].endswith(":"):
                self.block_op.append(set())
                self.bname2id[op[0][:-1]]=bcnt
                bcnt+=1
            self.block_op[-1].add(BlockOp(i,op.copy()))

        #calculate block pred and succ 
        self.sucB=[set() for _ in range(bcnt)]
        self.predB=[set() for _ in range(bcnt)]
        bcnt=0
        for op in self.ops:
            if op[0].endswith(":"):
                bcnt+=1
            elif op[0]=='br':
                for j in range(len(op)):
                    if op[j]=='label':
                        bid=self.bname2id[op[j+1][1:]]
                        self.sucB[bcnt-1].add(bid)
                        self.predB[bid].add(bcnt-1)

        self.SCCP(bcnt)
        self.LICM(bcnt)
        ###Linear Scan
        #calculate use,def
        useI=[]
        defI=[]
        useB=[set() for _ in range(bcnt)]
        defB=[set() for _ in range(bcnt)]
        segB=[() for _ in range(bcnt)]
        icnt=0
        bcnt=0
        l=0
        for i in range(len(self.ops)):
            op=self.ops[i]
            if op[0].startswith("%") or op[0] in ['store','call','ret','br']: #useful instruction
                icnt+=1
                defI.append(set())
                useI.append(set())
                if op[0].startswith("%"):
                    defI[-1].add(self.varId[op[0]])
                    defB[bcnt-1]=defB[bcnt-1].union({self.varId[op[0]]})
                    
                for j in range(1,len(op)):
                    if util.IsVar(op[j]):
                        useI[-1].add(self.varId[op[j]])
                useB[bcnt-1]=useB[bcnt-1].union(useI[-1].difference(defB[bcnt-1]))

            elif op[0].endswith(":"):#block start 
                if bcnt!=0:
                    segB[bcnt-1]=(l,icnt-1)
                l=icnt
                bcnt+=1
        segB[bcnt-1]=(l,icnt-1)

        #calculate inB,outB
        inB=[set() for _ in range(bcnt)]
        outB=[set() for _ in range(bcnt)]
        while True:
            flag=0
            for i in range(bcnt-1,-1,-1):
                newoutB=set()
                for each in self.sucB[i]:
                    newoutB=newoutB.union(inB[each])
                newinB=useB[i].union(newoutB.difference(defB[i]))
                if inB[i]!=newinB:
                    inB[i]=newinB
                    flag=1
                if outB[i]!=newoutB:
                    outB[i]=newoutB
                    flag=1
            if flag==0:
                break
        liveBefore=[set() for _ in range(icnt)]
        liveAfter=[set() for _ in range(icnt)]
        for i in range(bcnt):
            l,r=segB[i]
            for j in range(r,l-1,-1):#reverse scanning to calculate liveBefore[I] and liveAfter[I]
                liveAfter[j]=outB[i] if j==r else liveBefore[j+1]
                liveBefore[j]=useI[j].union(liveAfter[j].difference(defI[j]))

        #calculate start,end by scanning liveBefore[j] U defI[j]
        self.start=[-1 for _ in range(self.varCnt)]
        self.end=[-1 for _ in range(self.varCnt)]
        for i in range(icnt):
            for each in liveBefore[i].union(defI[i]):
                if self.start[each]==-1:
                    self.start[each]=i
                self.end[each]=i

        #eliminate all end==start+1 vars(vars not used after definition)
        #allocate regs
        allSeg=[]
        for i in range(self.paramNum,self.varCnt):
            if self.varStorable[i] and self.start[i]!=self.end[i]:
                allSeg.append(VarSegment(i,self.start[i],self.end[i]))
        allSeg.sort()
        active=set()#each element if of form (r,seg_index)
        free_regs=[0]*(util.regNum+util.paramNum-self.paramRegUsed)
        for i in range(len(allSeg)):
            seg=allSeg[i]
            if len(active)>0:
                x=min(active)
                if x[0]<seg.l:
                    seg.reg=allSeg[x[1]].reg
                    active.discard(x)
            if seg.reg==-1:
                if 0 in free_regs:
                    idx=free_regs.index(0)
                    free_regs[idx]=1
                    seg.reg=idx
                elif len(active)>0:
                    y=max(active)
                    if y[0]>seg.r:
                        seg.reg=allSeg[y[1]].reg
                        allSeg[y[1]].reg=-1
                        active.discard(y)
            if seg.reg!=-1:
                active.add((seg.r,i))

        for seg in allSeg:
            if seg.reg!=-1:
                id=util.regMap[util.useregs[seg.reg]] if seg.reg<util.regNum else util.paramStart+util.paramNum-(seg.reg-util.regNum)-1
                allocator.varpos[self.varName[seg.id]]=Position(reg=True,id=id)
                allocator.segOfUse[id].add((seg.l,seg.r))
        for i in range(self.paramNum):#function parameters
            pos=allocator.varpos.get(f"%param{i+1}")
            if pos and pos.reg:
                allocator.segOfUse[pos.id].add((-1,self.end[i]))

        ###Mem2Reg
        self.Mem2Reg={}
        for alloca_name in isalloca:
            if alloca_name not in self.alloca_used_in_other_ops:
                pos=allocator.varpos.get(alloca_name)
                if pos!=None and pos.reg:
                    self.Mem2Reg[alloca_name]=pos.id
                            



                    

    #add,sub,mul,sdiv(udiv),srem(urem),and,or,xor,shl,lshr,ashr,icmp,alloca,load,store,getelementptr,extractvalue,zext,br,call,ret,unreachable,freeze,phi
    def Parse(self,function:FunctionDescriptions):
        identifier=function.identifier
        allocator=self.functionAllocators[identifier]
        self.Optimize(allocator,function.block)
        icnt=0
        for i in range(len(self.ops)):
            op=self.ops[i]
            allocator.check_free() 
            if op[0].startswith("%") or op[0] in ['store','call','ret','br']:
                icnt+=1
            if op[0].startswith("%"):
                id=self.varId[op[0]]
                if self.end[id]==self.start[id] and not (op[2]=='call' and op[3][1:-1]=='get_i32'):#not used after this op
                    continue
                opcode=op[2]
                rd=op[0]
                if opcode in self.arithmeticOps:
                    size=op[3]
                    r1=allocator.allocate(op[4])
                    r2=allocator.allocate(op[5])
                    pos=allocator.allocate(rd)
                    if r1.const and r1.id<2048 and r1.id>=-2048 and opcode in ['add','and','or','xor']:
                        opcodeI=[Opcode.ADDI,Opcode.ANDI,Opcode.ORI,Opcode.XORI][['add','and','or','xor'].index(opcode)]
                        r2=self.PutInReg(r2,0)
                        self.ArithmeticEmit(opcodeI,pos,r2,r1.id)
                    elif r2.const and r2.id<2048 and r2.id>-2048 and opcode in ['add','and','or','xor','sub','shl','lshr','ashr']:
                        r1=self.PutInReg(r1,0)
                        if opcode=='sub':
                            self.ArithmeticEmit(Opcode.ADDI,pos,r1,-r2.id)
                        else:
                            opcodeI=[Opcode.ADDI,Opcode.ANDI,Opcode.ORI,Opcode.XORI,Opcode.SLLI,Opcode.SRLI,Opcode.SRAI][['add','and','or','xor','shl','lshr','ashr'].index(opcode)]
                            self.ArithmeticEmit(opcodeI,pos,r1,r2.id)
                    elif opcode=='mul' and ((r1.const and util.Get2Log(r1.id)!=-1) or (r2.const and util.Get2Log(r2.id)!=-1)):#trivial optimization: replace mul with slli if possible
                        if r1.const:
                            r2=self.PutInReg(r2,0)
                            self.ArithmeticEmit(Opcode.SLLI,pos,r2,util.Get2Log(r1.id))
                        elif r2.const:
                            r1=self.PutInReg(r1,0)
                            self.ArithmeticEmit(Opcode.SLLI,pos,r1,util.Get2Log(r2.id))
                    else:
                        opcodeN=[Opcode.ADD,Opcode.SUB,Opcode.MUL,Opcode.AND,Opcode.OR,Opcode.XOR,Opcode.SLL,Opcode.SRL,Opcode.SRA,Opcode.DIV,Opcode.DIVU,Opcode.REM,Opcode.REMU][self.arithmeticOps.index(opcode)]
                        r1=self.PutInReg(r1,0)
                        r2=self.PutInReg(r2,1)
                        self.ArithmeticEmit(opcodeN,pos,r1,r2)

                elif opcode =='icmp':#cmps
                    cmp=op[3]
                    size=op[4]
                    r1=allocator.allocate(op[5])
                    r2=allocator.allocate(op[6])
                    pos=allocator.allocate(rd)
                    if r2.const and r2.id<2048 and r2.id>=-2048 and cmp in ['slt','ult']:
                        opcodeI=Opcode.SLTI if cmp=='slt' else Opcode.SLTIU
                        r1=self.PutInReg(r1,0)
                        self.ArithmeticEmit(opcodeI,pos,r1,r2.id)
                    else:
                        r1=self.PutInReg(r1,0)
                        r2=self.PutInReg(r2,1)
                        r3=util.regMap[util.tempregs[2]]
                        if cmp=='slt':
                            self.ArithmeticEmit(Opcode.SLT,pos,r1,r2)
                        elif cmp=='sgt':
                            self.ArithmeticEmit(Opcode.SLT,pos,r2,r1)
                        elif cmp=='sge':
                            self.Emit(Opcode.SLT,r3,r1,r2)
                            self.ArithmeticEmit(Opcode.XORI,pos,r3,1)
                        elif cmp=='sle':
                            self.Emit(Opcode.SLT,r3,r2,r1)
                            self.ArithmeticEmit(Opcode.XORI,pos,r3,1)
                        elif cmp=='ult':
                            self.ArithmeticEmit(Opcode.SLTU,pos,r1,r2)
                        elif cmp=='ugt':
                            self.ArithmeticEmit(Opcode.SLTU,pos,r2,r1)
                        elif cmp=='uge':
                            self.Emit(Opcode.SLTU,r3,r1,r2)
                            self.ArithmeticEmit(Opcode.XORI,pos,r3,1)
                        elif cmp=='ule':
                            self.Emit(Opcode.SLTU,r3,r2,r1)
                            self.ArithmeticEmit(Opcode.XORI,pos,r3,1)
                        elif cmp=="eq":
                            self.Emit(Opcode.XOR,r3,r2,r1)
                            self.ArithmeticEmit(Opcode.SLTIU,pos,r3,1)
                        elif cmp=="ne":
                            self.Emit(Opcode.XOR,r3,r2,r1)
                            self.Emit(Opcode.SLTIU,r3,r3,1)
                            self.ArithmeticEmit(Opcode.XORI,pos,r3,1)


                elif opcode=='zext':#extend i1 to i32, nothing change
                    self.Mov(allocator.allocate(rd),allocator.allocate(op[4]))

                elif opcode=='freeze': #create a (), make it 0
                    allocator.addUnit(rd)

                elif opcode=='phi':#no phi!
                   continue

                elif opcode=='getelementptr':
                    type=op[3]
                    pos=allocator.allocate(op[0])
                    base=allocator.allocate(op[5])
                    idx=allocator.allocate(op[-1])
                    sp=util.regMap['sp']
                    if len(op)>8:#the first idx must be zero
                        if type.startswith("["):#array
                            innerSize=util.GetIRAllocSize(util.GetArrayInfo(type)[0])
                            r1=self.PutInReg(idx,1)
                            r3=util.regMap[util.tempregs[3]]
                            if util.Get2Log(innerSize)!=-1:
                                self.Emit(Opcode.SLLI,r3,r1,util.Get2Log(innerSize))
                            else:
                                r2=self.LoadConst(innerSize,2)
                                self.Emit(Opcode.MUL,r3,r1,r2)
                            if base.stk_offset!=None:
                                if base.stk_offset<2048:
                                    self.Emit(Opcode.ADDI,r3,r3,base.stk_offset)
                                else:
                                    self.Emit(Opcode.ADD,r3,r3,self.LoadConst(base.stk_offset,1))
                                self.ArithmeticEmit(Opcode.ADD,pos,sp,r3)
                            else:
                                r0=self.PutInReg(base)
                                self.ArithmeticEmit(Opcode.ADD,pos,r0,r3)
                        else:#struct, idx must be const
                            offset=util.GetFieldOffset(type,idx.id)+(base.stk_offset if base.stk_offset!=None else 0)
                            if offset<2048:
                                self.ArithmeticEmit(Opcode.ADDI,pos,sp if base.stk_offset!=None else self.PutInReg(base),offset)
                            else:
                                self.ArithmeticEmit(Opcode.ADD,pos,sp if base.stk_offset!=None else self.PutInReg(base),self.LoadConst(offset,1))
                    else:
                        size=util.GetIRAllocSize(type)
                        r1=self.PutInReg(idx,1)
                        r3=util.regMap[util.tempregs[3]]
                        if util.Get2Log(size)!=-1:
                            self.Emit(Opcode.SLLI,r3,r1,util.Get2Log(size))
                        else:
                            r2=self.LoadConst(size,2)
                            self.Emit(Opcode.MUL,r3,r1,r2)
                        if base.stk_offset!=None:
                            if base.stk_offset<2048:
                                self.Emit(Opcode.ADDI,r3,r3,base.stk_offset)
                            else:
                                self.Emit(Opcode.ADD,r3,r3,self.LoadConst(base.stk_offset,1))
                            self.ArithmeticEmit(Opcode.ADD,pos,sp,r3)
                        else:
                            r0=self.PutInReg(base)
                            self.ArithmeticEmit(Opcode.ADD,pos,r0,r3)

                elif opcode=='extractvalue':#Vec, const 
                    pos=allocator.allocate(op[0])
                    base=allocator.allocate(op[4])
                    idx=int(op[-1])
                    if pos.reg:
                        r1,imm=self.GetStackOffset(base.id+idx*4,True) if base.id>=0 else self.GetStackOffset(-base.id+idx*4,False)
                        self.Emit(Opcode.LW,pos.id,r1,imm)
                    else: 
                        self.LoadStackOffset(base.id+idx*4,0,True) if base.id>=0 else self.LoadStackOffset(-base.id+idx*4,0,False)
                        self.Load(pos, util.regMap[util.tempregs[0]])

                elif opcode=='alloca':
                    if op[0] in self.Mem2Reg:
                        continue
                    size=util.GetIRAllocSize(op[3])
                    offset=allocator.stk_offset
                    allocator.stk_offset+=size
                    pos=allocator.allocate(op[0])
                    pos.stk_offset=offset
                    sp=util.regMap['sp']

                    if offset<2048:
                        self.ArithmeticEmit(Opcode.ADDI,pos,sp,offset)
                    else:
                        self.ArithmeticEmit(Opcode.ADD,pos,sp,self.LoadConst(offset,0))

                elif opcode=='load':
                    size=util.GetIRAllocSize(op[3])
                    if size==0:
                        allocator.addUnit(op[0])
                        continue
                    pos=allocator.allocate(op[0],size)
                    base=allocator.allocate(op[5])
                    if op[5] in self.Mem2Reg:
                        self.Mov(pos,base)
                        continue
                    r1=self.PutInReg(base,0,True)
                    if size==4:#no need to call the internal.memcpy function when load size<=4
                        self.Load(pos,r1)
                    else:
                        self.LoadStackOffset(pos.id,1)#op[0] must be allocated on stack
                        self.LoadConst(size,2)
                        self.Emit(Opcode.JAL,util.regMap['t6'],0,0,"internal.memcpy")

                elif opcode=='call': #nonvoid call
                    retval=op[0]
                    retsize=util.GetIRAllocSize(op[3])
                    funcName=op[4][1:-1]
                    paramList=[]
                    for i in range(5,len(op)-1,2):
                        size=util.GetIRAllocSize(op[i])
                        name=op[i+1]
                        paramList.append((size,name))
                    self.Call(icnt-1,function,funcName,paramList,retval,retsize)#Call Function

                
            elif op[0]=='br':#jmp
                if op[1]=='i1':#conditional jump
                    cond,block1,block2=op[2], identifier+'.'+op[4][1:], identifier+'.'+op[6][1:]
                    r1=self.PutInReg(allocator.allocate(cond))
                    x0=util.regMap['zero']#zero
                    self.Emit(Opcode.BNE,0,r1,x0,block1)
                    self.Emit(Opcode.JAL,x0,0,0,block2)
                else:
                    block=identifier+'.'+op[2][1:]
                    self.Emit(Opcode.JAL,0,0,0,block)

            elif op[0]=='store':
                size=util.GetIRAllocSize(op[1])
                if size==0:
                    continue
                pos=allocator.allocate(op[2])
                dest=allocator.allocate(op[4])
                if op[4] in self.Mem2Reg:
                    self.Mov(dest,pos)
                    continue
                r1=self.PutInReg(dest,1,True)
                if size<=4:#no need to call the internal.memcpy function when load size<=4
                    self.Store(pos,r1)
                else:
                    self.LoadStackOffset(pos.id,0,True) if pos.id>=0 else self.LoadStackOffset(-pos.id,0,False)#must be on stack
                    self.LoadConst(size,2)
                    self.Emit(Opcode.JAL,util.regMap['t6'],0,0,"internal.memcpy")


            elif op[0]=='unreachable':#nothing happens
                pass

            elif op[0]=='call':#void call
                funcName=op[2][1:-1]
                paramList=[]
                for i in range(3,len(op)-1,2):
                    size=util.GetIRAllocSize(op[i])
                    name=op[i+1]
                    paramList.append((size,name))
                self.Call(icnt-1,function,funcName,paramList)

            elif op[0]=='ret':
                retsize=util.GetIRAllocSize(op[1])
                retval=allocator.allocate(op[2])
                if retsize==4:#pass with a0
                    self.Mov(Position(reg=True,id=util.regMap['a0']),retval)
                elif retsize>4:
                    self.LoadStackOffset(retval.id,0,True) if retval.id>=0 else self.LoadStackOffset(-retval.id,0,False)#must be allocated on stack
                    self.LoadStackOffset(8,1,False)
                    self.LoadConst(retsize,2)
                    self.Emit(Opcode.JAL,util.regMap['t6'],0,0,"internal.memcpy")
                self.Emit(Opcode.JAL,0,0,0,f"{identifier}.return")#return block
                    

            elif op[0].endswith(":"):#block start
                block=identifier+'.'+op[0][:-1]
                self.Emit(Opcode.BLOCK,0,0,0,block)

        ra=util.regMap['ra']
        sp=util.regMap['sp']
        gp=util.regMap['gp']
        prev_ops=[Op(Opcode.BLOCK,0,0,0,f"{identifier}.real_entry"),Op(Opcode.SW,ra,sp,-4)]
        offset=(8+allocator.stk_offset+15)//16*16# sp -= 8+final_stk_offset, aligned with 16
        framesize=offset
        if offset<=2048:
            prev_ops.append(Op(Opcode.ADDI,sp,sp,-offset))
        else:
            rd=util.regMap['t3']
            if offset%4096>2048:
                prev_ops.append(Op(Opcode.LUI,rd,(-((offset>>12)+1))%(1<<20)))
                offset=4096-offset%4096
            else:
                prev_ops.append(Op(Opcode.LUI,rd,(-(offset>>12))%(1<<20)))
                offset=-(offset%4096)
            prev_ops.append(Op(Opcode.ADDI,rd,rd,offset))
            prev_ops.append(Op(Opcode.ADD,sp,sp,rd))
        self.asm=prev_ops+self.asm

        #return
        self.Emit(Opcode.BLOCK,0,0,0,f"{identifier}.return")
        self.Add(sp,framesize)
        self.Emit(Opcode.LW,gp,sp,-8)
        self.Emit(Opcode.LW,ra,sp,-4)
        self.Emit(Opcode.JALR,0,ra,0)



    def DCE(self,ops:list[Op])->list[Op]:
        replica=[-1]*32
        def Find(x:int)->int:
            if x>=0 and x<32:
                while replica[x]!=-1:
                    x=replica[x]
            return x
        def Kill(rd:int):
            replica[rd] = -1
            for i in range(1, 32):
                if replica[i] == rd:
                    replica[i] = -1
        
        newops=[]
        for op in ops:
            if op.opcode!=Opcode.LUI:
                op.r1=Find(op.r1)
            if op.opcode not in [Opcode.ADDI,Opcode.ANDI,Opcode.ORI,Opcode.XORI,Opcode.SLLI,Opcode.SRLI,Opcode.SRAI,Opcode.SLTI,Opcode.SLTIU,Opcode.SW,Opcode.LW,Opcode.JAL,Opcode.JALR,Opcode.LUI]:
                op.r2=Find(op.r2)
            newops.append(op)
            if op.opcode in [Opcode.BLOCK,Opcode.JAL,Opcode.JALR,Opcode.BNE]:
                replica=[-1]*32
            elif op.opcode==Opcode.ADDI and op.r2==0: #can replicate register
                if op.rd==op.r1:#dead code
                    newops.pop()
                else:
                    Kill(op.rd)
                    replica[op.rd]=op.r1
            elif op.opcode!=Opcode.SW:
                Kill(op.rd)
        discards=set()
        lstDef=[-1]*32
        used=[0]*32
        for i in range(len(newops)):
            op=newops[i]
            if op.opcode in [Opcode.BLOCK,Opcode.JAL,Opcode.JALR,Opcode.BNE]:
                lstDef=[-1]*32
                used=[0]*32
            elif op.opcode==Opcode.SW:
                used[op.rd]=used[op.r1]=1
            else:
                if op.opcode!=Opcode.LUI:
                    used[op.r1]=1
                    if op.opcode not in [Opcode.ADDI,Opcode.ANDI,Opcode.ORI,Opcode.XORI,Opcode.SLLI,Opcode.SRLI,Opcode.SRAI,Opcode.SLTI,Opcode.SLTIU,Opcode.LW]:
                        used[op.r2]=1
                    if used[op.rd]==0 and lstDef[op.rd]!=-1:
                        discards.add(lstDef[op.rd])
                used[op.rd]=0
                lstDef[op.rd]=i
        return [newops[i] for i in range(len(newops)) if i not in discards]


    
    def Write(self,function:Function,f):#Output
        function.ops=self.DCE(function.ops)
        for op in function.ops:
            if op.opcode==Opcode.ADD:
                f.write(util.prune1(f"add x{op.rd}, x{op.r1}, x{op.r2}"))
            elif op.opcode==Opcode.SUB:
                f.write(util.prune1(f"sub x{op.rd}, x{op.r1}, x{op.r2}"))
            elif op.opcode==Opcode.AND:
                f.write(util.prune1(f"and x{op.rd}, x{op.r1}, x{op.r2}"))
            elif op.opcode==Opcode.OR:
                f.write(util.prune1(f"or x{op.rd}, x{op.r1}, x{op.r2}"))
            elif op.opcode==Opcode.XOR:
                f.write(util.prune1(f"xor x{op.rd}, x{op.r1}, x{op.r2}"))
            elif op.opcode==Opcode.SLL:
                f.write(util.prune1(f"sll x{op.rd}, x{op.r1}, x{op.r2}"))
            elif op.opcode==Opcode.SRL:
                f.write(util.prune1(f"srl x{op.rd}, x{op.r1}, x{op.r2}"))
            elif op.opcode==Opcode.SRA:
                f.write(util.prune1(f"sra x{op.rd}, x{op.r1}, x{op.r2}"))
            elif op.opcode==Opcode.SLT:
                f.write(util.prune1(f"slt x{op.rd}, x{op.r1}, x{op.r2}"))
            elif op.opcode==Opcode.SLTU:
                f.write(util.prune1(f"sltu x{op.rd}, x{op.r1}, x{op.r2}"))
            elif op.opcode==Opcode.MUL:
                f.write(util.prune1(f"mul x{op.rd}, x{op.r1}, x{op.r2}"))
            elif op.opcode==Opcode.DIV:
                f.write(util.prune1(f"div x{op.rd}, x{op.r1}, x{op.r2}"))
            elif op.opcode==Opcode.DIVU:
                f.write(util.prune1(f"divu x{op.rd}, x{op.r1}, x{op.r2}"))
            elif op.opcode==Opcode.DIV:
                f.write(util.prune1(f"div x{op.rd}, x{op.r1}, x{op.r2}"))
            elif op.opcode==Opcode.REM:
                f.write(util.prune1(f"rem x{op.rd}, x{op.r1}, x{op.r2}"))            
            elif op.opcode==Opcode.REMU:
                f.write(util.prune1(f"remu x{op.rd}, x{op.r1}, x{op.r2}"))
            elif op.opcode==Opcode.ADDI:
                f.write(util.prune1(f"addi x{op.rd}, x{op.r1}, {op.r2}"))
            elif op.opcode==Opcode.ANDI:
                f.write(util.prune1(f"andi x{op.rd}, x{op.r1}, {op.r2}"))
            elif op.opcode==Opcode.ORI:
                f.write(util.prune1(f"ori x{op.rd}, x{op.r1}, {op.r2}"))
            elif op.opcode==Opcode.XORI:
                f.write(util.prune1(f"xori x{op.rd}, x{op.r1}, {op.r2}"))
            elif op.opcode==Opcode.SLLI:
                f.write(util.prune1(f"slli x{op.rd}, x{op.r1}, {op.r2}"))
            elif op.opcode==Opcode.SRLI:
                f.write(util.prune1(f"srli x{op.rd}, x{op.r1}, {op.r2}"))
            elif op.opcode==Opcode.SRAI:
                f.write(util.prune1(f"srai x{op.rd}, x{op.r1}, {op.r2}"))
            elif op.opcode==Opcode.SLTI:
                f.write(util.prune1(f"slti x{op.rd}, x{op.r1}, {op.r2}"))
            elif op.opcode==Opcode.SLTIU:
                f.write(util.prune1(f"sltiu x{op.rd}, x{op.r1}, {op.r2}"))
            elif op.opcode==Opcode.LW:
                f.write(util.prune1(f"lw x{op.rd}, {op.r2}(x{op.r1})"))
            elif op.opcode==Opcode.SW:
                f.write(util.prune1(f"sw x{op.rd}, {op.r2}(x{op.r1})"))
            elif op.opcode==Opcode.BNE:
                f.write(util.prune1(f"bne x{op.r1}, x{op.r2}, {op.label}"))
            elif op.opcode==Opcode.JAL:
                f.write(util.prune1(f"jal x{op.rd}, {op.label}"))
            elif op.opcode==Opcode.JALR:
                f.write(util.prune1(f"jalr x{op.rd}, {op.r2}(x{op.r1})"))
            elif op.opcode==Opcode.LUI:
                f.write(util.prune1(f"lui x{op.rd}, {op.r1}"))
            elif op.opcode==Opcode.BLOCK:
                f.write(f"{op.label}:\n")

 


    def Generate(self):
        #register parameters
        for function in self.functions:
            if function.identifier in util.inlineMap:
                continue
            self.Register(function)

        for function in self.functions:
            if function.identifier in self.reservedFunctionName or function.identifier in util.inlineMap:
                continue
            self.varId={}
            self.varStorable=[]
            self.varName=[]
            self.paramRegUsed=0
            for i in range(function.param_num):
                size=util.GetIRAllocSize(function.param_types[i])
                self.varId[f"%param{i+1}"]=i
                self.varStorable.append(size<=4)
                self.paramRegUsed=min(util.paramNum,self.paramRegUsed+(size<=4))
                self.varName.append(f"%param{i+1}")
            self.varCnt=self.paramNum=function.param_num
            self.asm=[]
            self.Parse(function)
            self.gen.append(Function(identifier=function.identifier,ops=self.asm))
        memcpy='''internal.memcpy:\n    lw a1, 0(t3)\n    sw a1, 0(t4)\n    addi t3, t3, 4\n    addi t4, t4, 4\n    addi t5, t5, -4\n    beq t5, x0, internal.memcpy.ret\n    jal x0, internal.memcpy\ninternal.memcpy.ret:\n    jalr x0, 0(t6)\n'''
        #t3 for src, t4 for dest, t5 for size, t6 for ret_addr

        #output
        with open("prefix.in","r") as f:
            prefix=f.read()
        with open(self.output,"w") as f:
            f.write(prefix)
            for each in self.gen:
                self.Write(each,f)
            f.write(memcpy)