from __future__ import annotations
from dataclasses import dataclass,field
from enum import Enum

class VarSegment:
    def __init__(self,id:int,l:int,r:int):
        self.id=id
        self.l=l
        self.r=r
        self.reg=-1
    def __lt__(self,other):
        return self.l<other.l

class BlockOp:
    def __init__(self,id:int,op:list[str]):
        self.id=id
        self.op=op

    def __lt__(self,other):
        return self.id<other.id
    
@dataclass
class Memory:
    overdefined: bool=True
    value: int=0
    dead: bool=False#dead if used in ops besides store,load.
    def union(self,other:Memory):
        if self.dead or other.dead:
            self.dead=True
        elif (self.overdefined or other.overdefined) or (self.value!=other.value):
            self.overdefined=True
       

class Opcode(Enum):
    ADD = 1
    SUB = 2 
    AND = 3
    OR = 4
    XOR = 5
    SLL = 6
    SRL = 7
    SRA = 8
    SLT = 9
    SLTU = 10
    ADDI = 11
    ANDI = 12
    ORI = 13
    XORI = 14
    SLLI =15
    SRLI = 16
    SRAI = 17
    SLTI = 18
    SLTIU = 19
    LW = 24
    SW = 25
    BNE = 26
    JAL = 27
    JALR = 28
    MUL = 29
    DIV = 30
    DIVU = 31
    REM = 32
    REMU = 33
    LUI = 34
    BLOCK = 35


@dataclass
class FunctionDescriptions:
    identifier: str
    param_types: list[str] #type used in ir
    param_num: int
    ret_size: int
    block: list[str]#split by '\n'
    
@dataclass
class Position:
    reg: bool #whether stored in register
    id: int #register id/ stack offset,signed 32
    const: bool=False #whether is constant
    stk_offset: int|None = None #used specially for alloca values in stack addr rematerialization


@dataclass
class Op:
    opcode: int
    rd: int
    r1: int
    r2: int=0
    label: str=None #reserved for branch op

@dataclass
class Function:
    identifier: str
    ops: list[Op]
