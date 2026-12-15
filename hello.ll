target triple = "riscv32-unknown-unknown-elf"

declare void @print_i32(i32)
declare void @println_i32(i32)
declare i32 @get_i32()
declare ptr @__rx_alloc(i32, i32)

%Vec = type{ i32, i32, ptr }

%Internal.Unit = type{  }

define %Internal.Unit @rx_source_main(){
entry:
    %temp2 = alloca i32
    %temp1 =  call i32 @get_i32(  )
    store i32 %temp1, ptr %temp2
    %var1 = alloca i32
    store i32 %temp1, ptr %var1
    %temp4 = alloca i32
    %temp3 =  call i32 @get_i32(  )
    store i32 %temp3, ptr %temp4
    %var2 = alloca i32
    store i32 %temp3, ptr %var2
    %temp5 = alloca %Vec
    %temp7 = call ptr @__rx_alloc( i32 8, i32 4 )
    %temp8 = getelementptr %Vec, ptr %temp5, i32 0, i32 0
    store i32 0, ptr %temp8
    %temp9 = getelementptr %Vec, ptr %temp5, i32 0, i32 1
    store i32 2, ptr %temp9
    %temp10 = getelementptr %Vec, ptr %temp5, i32 0, i32 2
    store ptr %temp7, ptr %temp10
    %temp6 = load %Vec, ptr %temp5
    %var3 = alloca %Vec
    store %Vec %temp6, ptr %var3
    %var4 = alloca i32
    store i32 0, ptr %var4
    %temp11 = alloca %Internal.Unit
    store %Internal.Unit zeroinitializer, ptr %temp11
    br label %block1
block1:
    %temp12 = load i32, ptr %var1
    %temp13 = load i32, ptr %var4
    %temp14 = icmp ult i32 %temp13, %temp12
    br i1 %temp14, label %block2, label %block3
block2:
    %var5 = alloca i32
    store i32 0, ptr %var5
    %temp17 = alloca %Internal.Unit
    store %Internal.Unit zeroinitializer, ptr %temp17
    br label %block4
block4:
    %temp18 = load i32, ptr %var1
    %temp19 = load i32, ptr %var5
    %temp20 = icmp ult i32 %temp19, %temp18
    br i1 %temp20, label %block5, label %block6
block5:
    %temp23 = load i32, ptr %var2
    %temp25 = alloca i32
    %inline_ans1 = alloca i32
    br label %blockinline1_entry
    br label %blockinline1_entry
blockinline1_entry:
    %inline1_prm1 = alloca ptr
    store ptr %var2, ptr %inline1_prm1
    %inline1_temp1 = load ptr, ptr %inline1_prm1
    %inline1_temp2 = load i32, ptr %inline1_temp1
    %inline1_temp6 = and i32 13, 31
    %inline1_temp3 = shl i32 %inline1_temp2, %inline1_temp6
    %inline1_temp7 = load ptr, ptr %inline1_prm1
    %inline1_temp8 = load i32, ptr %inline1_temp7
    %inline1_temp9 = xor i32 %inline1_temp8, %inline1_temp3
    store i32 %inline1_temp9, ptr %inline1_temp7
    %inline1_temp11 = freeze %Internal.Unit zeroinitializer
    %inline1_temp12 = load ptr, ptr %inline1_prm1
    %inline1_temp13 = load i32, ptr %inline1_temp12
    %inline1_temp17 = and i32 17, 31
    %inline1_temp14 = lshr i32 %inline1_temp13, %inline1_temp17
    %inline1_temp18 = load ptr, ptr %inline1_prm1
    %inline1_temp19 = load i32, ptr %inline1_temp18
    %inline1_temp20 = xor i32 %inline1_temp19, %inline1_temp14
    store i32 %inline1_temp20, ptr %inline1_temp18
    %inline1_temp22 = freeze %Internal.Unit zeroinitializer
    %inline1_temp23 = load ptr, ptr %inline1_prm1
    %inline1_temp24 = load i32, ptr %inline1_temp23
    %inline1_temp28 = and i32 5, 31
    %inline1_temp25 = shl i32 %inline1_temp24, %inline1_temp28
    %inline1_temp29 = load ptr, ptr %inline1_prm1
    %inline1_temp30 = load i32, ptr %inline1_temp29
    %inline1_temp31 = xor i32 %inline1_temp30, %inline1_temp25
    store i32 %inline1_temp31, ptr %inline1_temp29
    %inline1_temp33 = freeze %Internal.Unit zeroinitializer
    %inline1_temp34 = load ptr, ptr %inline1_prm1
    %inline1_temp35 = load i32, ptr %inline1_temp34
    store i32 %inline1_temp35, ptr %inline_ans1
    br label %blockretinline1
blockretinline1:
    %temp24 = load i32, ptr %inline_ans1
    store i32 %temp24, ptr %temp25
    %var6 = alloca i32
    store i32 %temp24, ptr %var6
    %temp26 = load i32, ptr %var5
    %temp27 = load i32, ptr %var4
    %temp28 = icmp eq i32 %temp27, %temp26
    %temp46 = alloca i32
    br i1 %temp28, label %block7, label %block8
block7:
    store i32 0, ptr %temp46
    br label %block9
block8:
    %temp30 = load i32, ptr %var6
    %temp31 = urem i32 %temp30, 5
    %temp34 = icmp eq i32 %temp31, 0
    %temp44 = alloca i32
    br i1 %temp34, label %block10, label %block11
block10:
    store i32 1000000, ptr %temp44
    br label %block12
block11:
    %temp36 = load i32, ptr %var6
    %temp37 = urem i32 %temp36, 100
    %temp40 = add i32 %temp37, 1
    store i32 %temp40, ptr %temp44
    br label %block12
block12:
    %temp43 = load i32, ptr %temp44
    store i32 %temp43, ptr %temp46
    br label %block9
block9:
    %temp45 = load i32, ptr %temp46
    %var7 = alloca i32
    store i32 %temp45, ptr %var7
    %temp47 = load %Vec, ptr %var3
    %temp48 = load i32, ptr %var7
    %temp50 = getelementptr %Vec, ptr %var3, i32 0, i32 0
    %temp53 = load i32, ptr %temp50
    %temp60 = add i32 %temp53,1
    store i32 %temp60, ptr %temp50
    %temp51 = getelementptr %Vec, ptr %var3, i32 0, i32 1
    %temp54 = load i32, ptr %temp51
    %temp52 = getelementptr %Vec, ptr %var3, i32 0, i32 2
    %temp56 = load ptr, ptr %temp52
    %temp57 = icmp eq i32 %temp53, %temp54
    br i1 %temp57, label %block13, label %block14
block13:
    %temp58 =  add i32 %temp54, %temp54
    %temp55 = mul i32 %temp58, 4
    %temp59 = call ptr @__rx_alloc( i32 %temp55, i32 4 )
    store ptr %temp59, ptr %temp52
    store i32 %temp58, ptr %temp51
    %temp61 = alloca i32
    store i32 0, ptr %temp61
    br label %block15
block15:
    %temp63 = load i32, ptr %temp61
    %temp65 = getelementptr i32, ptr %temp56, i32 %temp63
    %temp66 = load i32, ptr %temp65
    %temp67 = getelementptr i32, ptr %temp59, i32 %temp63
    store i32 %temp66, ptr %temp67
    %temp64 = add i32 %temp63, 1
    store i32 %temp64, ptr %temp61
    %temp68 = icmp ne i32 %temp64, %temp53
    br i1 %temp68, label %block15,label %block14
block14:
    %temp70 = load ptr, ptr %temp52
    %temp69 = getelementptr i32, ptr %temp70, i32 %temp53
    store i32 %temp48, ptr %temp69
    %temp62 = freeze %Internal.Unit zeroinitializer
    %temp71 = load i32, ptr %var5
    %temp72 = add i32 %temp71, 1
    store i32 %temp72, ptr %var5
    %temp74 = freeze %Internal.Unit zeroinitializer
    %temp75 = freeze %Internal.Unit zeroinitializer
    br label %block4
block6:
    %temp76 = load %Internal.Unit, ptr %temp17
    %temp77 = load i32, ptr %var4
    %temp78 = add i32 %temp77, 1
    store i32 %temp78, ptr %var4
    %temp80 = freeze %Internal.Unit zeroinitializer
    %temp81 = freeze %Internal.Unit zeroinitializer
    br label %block1
block3:
    %temp82 = load %Internal.Unit, ptr %temp11
    %var8 = alloca i32
    store i32 0, ptr %var8
    %temp83 = alloca %Internal.Unit
    store %Internal.Unit zeroinitializer, ptr %temp83
    br label %block16
block16:
    %temp84 = load i32, ptr %var1
    %temp85 = load i32, ptr %var8
    %temp86 = icmp ult i32 %temp85, %temp84
    br i1 %temp86, label %block17, label %block18
block17:
    %temp89 = load i32, ptr %var4
    store i32 0, ptr %var4
    %temp90 = freeze %Internal.Unit zeroinitializer
    %temp91 = alloca %Internal.Unit
    store %Internal.Unit zeroinitializer, ptr %temp91
    br label %block19
block19:
    %temp92 = load i32, ptr %var1
    %temp93 = load i32, ptr %var4
    %temp94 = icmp ult i32 %temp93, %temp92
    br i1 %temp94, label %block20, label %block21
block20:
    %var9 = alloca i32
    store i32 0, ptr %var9
    %temp97 = alloca %Internal.Unit
    store %Internal.Unit zeroinitializer, ptr %temp97
    br label %block22
block22:
    %temp98 = load i32, ptr %var1
    %temp99 = load i32, ptr %var9
    %temp100 = icmp ult i32 %temp99, %temp98
    br i1 %temp100, label %block23, label %block24
block23:
    %temp103 = load %Vec, ptr %var3
    %temp104 = load i32, ptr %var4
    %temp105 = load i32, ptr %var1
    %temp106 = mul i32 %temp104, %temp105
    %temp109 = load i32, ptr %var8
    %temp110 = add i32 %temp106, %temp109
    %temp115 = getelementptr %Vec, ptr %var3, i32 0, i32 2
    %temp116 = load ptr, ptr %temp115
    %temp117 = getelementptr i32, ptr %temp116, i32 %temp110
    %temp114 = load i32, ptr %temp117
    %temp118 = load %Vec, ptr %var3
    %temp119 = load i32, ptr %var8
    %temp120 = load i32, ptr %var1
    %temp121 = mul i32 %temp119, %temp120
    %temp124 = load i32, ptr %var9
    %temp125 = add i32 %temp121, %temp124
    %temp130 = getelementptr %Vec, ptr %var3, i32 0, i32 2
    %temp131 = load ptr, ptr %temp130
    %temp132 = getelementptr i32, ptr %temp131, i32 %temp125
    %temp129 = load i32, ptr %temp132
    %temp133 = add i32 %temp114, %temp129
    %var10 = alloca i32
    store i32 %temp133, ptr %var10
    %temp136 = load %Vec, ptr %var3
    %temp137 = load i32, ptr %var4
    %temp138 = load i32, ptr %var1
    %temp139 = mul i32 %temp137, %temp138
    %temp142 = load i32, ptr %var9
    %temp143 = add i32 %temp139, %temp142
    %temp148 = getelementptr %Vec, ptr %var3, i32 0, i32 2
    %temp149 = load ptr, ptr %temp148
    %temp150 = getelementptr i32, ptr %temp149, i32 %temp143
    %temp147 = load i32, ptr %temp150
    %temp151 = load i32, ptr %var10
    %temp152 = icmp slt i32 %temp151, %temp147
    br i1 %temp152, label %block25, label %block26
block25:
    %temp155 = load i32, ptr %var10
    %temp156 = load %Vec, ptr %var3
    %temp157 = load i32, ptr %var4
    %temp158 = load i32, ptr %var1
    %temp159 = mul i32 %temp157, %temp158
    %temp162 = load i32, ptr %var9
    %temp163 = add i32 %temp159, %temp162
    %temp168 = getelementptr %Vec, ptr %var3, i32 0, i32 2
    %temp169 = load ptr, ptr %temp168
    %temp170 = getelementptr i32, ptr %temp169, i32 %temp163
    %temp167 = load i32, ptr %temp170
    store i32 %temp155, ptr %temp170
    %temp171 = freeze %Internal.Unit zeroinitializer
    %temp172 = freeze %Internal.Unit zeroinitializer
    br label %block26
block26:
    %temp173 = freeze %Internal.Unit zeroinitializer
    %temp174 = load i32, ptr %var9
    %temp175 = add i32 %temp174, 1
    store i32 %temp175, ptr %var9
    %temp177 = freeze %Internal.Unit zeroinitializer
    %temp178 = freeze %Internal.Unit zeroinitializer
    br label %block22
block24:
    %temp179 = load %Internal.Unit, ptr %temp97
    %temp180 = load i32, ptr %var4
    %temp181 = add i32 %temp180, 1
    store i32 %temp181, ptr %var4
    %temp183 = freeze %Internal.Unit zeroinitializer
    %temp184 = freeze %Internal.Unit zeroinitializer
    br label %block19
block21:
    %temp185 = load %Internal.Unit, ptr %temp91
    %temp186 = load i32, ptr %var8
    %temp187 = add i32 %temp186, 1
    store i32 %temp187, ptr %var8
    %temp189 = freeze %Internal.Unit zeroinitializer
    %temp190 = freeze %Internal.Unit zeroinitializer
    br label %block16
block18:
    %temp191 = load %Internal.Unit, ptr %temp83
    %temp192 = load %Vec, ptr %var3
    %temp194 = alloca i32
    %inline_ans2 = alloca i32
    br label %blockinline2_entry
    br label %blockinline2_entry
blockinline2_entry:
    %inline2_prm1 = alloca ptr
    store ptr %var3, ptr %inline2_prm1
    %inline2_var1 = alloca i32
    store i32 2166136261, ptr %inline2_var1
    %inline2_var2 = alloca i32
    store i32 0, ptr %inline2_var2
    %inline2_temp1 = alloca %Internal.Unit
    store %Internal.Unit zeroinitializer, ptr %inline2_temp1
    br label %blockinline2_block1
blockinline2_block1:
    %inline2_temp2 = load ptr, ptr %inline2_prm1
    %inline2_temp4 = getelementptr %Vec, ptr %inline2_temp2, i32 0, i32 0
    %inline2_temp3 = load i32, ptr %inline2_temp4
    %inline2_temp5 = load i32, ptr %inline2_var2
    %inline2_temp6 = icmp ult i32 %inline2_temp5, %inline2_temp3
    br i1 %inline2_temp6, label %blockinline2_block2, label %blockinline2_block3
blockinline2_block2:
    %inline2_temp9 = load i32, ptr %inline2_var1
    %inline2_temp10 = load ptr, ptr %inline2_prm1
    %inline2_temp11 = load i32, ptr %inline2_var2
    %inline2_temp12 = load %Vec, ptr %inline2_temp10
    %inline2_temp15 = getelementptr %Vec, ptr %inline2_temp10, i32 0, i32 2
    %inline2_temp16 = load ptr, ptr %inline2_temp15
    %inline2_temp17 = getelementptr i32, ptr %inline2_temp16, i32 %inline2_temp11
    %inline2_temp14 = load i32, ptr %inline2_temp17
    %inline2_temp18 = xor i32 %inline2_temp9, %inline2_temp14
    %inline2_temp21 = mul i32 %inline2_temp18, 16777619
    %inline2_temp24 = load i32, ptr %inline2_var1
    store i32 %inline2_temp21, ptr %inline2_var1
    %inline2_temp25 = freeze %Internal.Unit zeroinitializer
    %inline2_temp26 = load i32, ptr %inline2_var2
    %inline2_temp27 = add i32 %inline2_temp26, 1
    store i32 %inline2_temp27, ptr %inline2_var2
    %inline2_temp29 = freeze %Internal.Unit zeroinitializer
    %inline2_temp30 = freeze %Internal.Unit zeroinitializer
    br label %blockinline2_block1
blockinline2_block3:
    %inline2_temp31 = load %Internal.Unit, ptr %inline2_temp1
    %inline2_temp32 = load i32, ptr %inline2_var1
    store i32 %inline2_temp32, ptr %inline_ans2
    br label %blockretinline2
blockretinline2:
    %temp193 = load i32, ptr %inline_ans2
    store i32 %temp193, ptr %temp194
    call void @println_i32( i32 %temp193 )
    %temp195 = freeze %Internal.Unit zeroinitializer
    %temp196 = load %Vec, ptr %var3
    %temp197 = load i32, ptr %var1
    %temp198 = sub i32 %temp197, 1
    %temp203 = getelementptr %Vec, ptr %var3, i32 0, i32 2
    %temp204 = load ptr, ptr %temp203
    %temp205 = getelementptr i32, ptr %temp204, i32 %temp198
    %temp202 = load i32, ptr %temp205
    call void @println_i32( i32 %temp202 )
    %temp206 = freeze %Internal.Unit zeroinitializer
    %temp207 = freeze %Internal.Unit zeroinitializer
    ret %Internal.Unit %temp207
}

define i32 @main(){
    call %Internal.Unit @rx_source_main( )
    ret i32 0
}

