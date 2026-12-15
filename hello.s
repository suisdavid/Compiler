	.attribute	4, 16
	.attribute	5, "rv32i2p1_m2p0_zmmul1p0"
	.file	"hello.ll"
	.text
	.globl	rx_source_main                  # -- Begin function rx_source_main
	.p2align	2
	.type	rx_source_main,@function
rx_source_main:                         # @rx_source_main
	.cfi_startproc
# %bb.0:                                # %entry
	addi	sp, sp, -160
	.cfi_def_cfa_offset 160
	sw	ra, 156(sp)                     # 4-byte Folded Spill
	sw	s0, 152(sp)                     # 4-byte Folded Spill
	.cfi_offset ra, -4
	.cfi_offset s0, -8
	addi	s0, sp, 160
	.cfi_def_cfa s0, 0
	call	get_i32
	sw	a0, -12(s0)
	sw	a0, -16(s0)
	call	get_i32
	sw	a0, -20(s0)
	sw	a0, -24(s0)
	li	a0, 8
	li	a1, 4
	call	__rx_alloc
	mv	a1, a0
	li	a0, 0
	sw	a0, -40(s0)
	li	a2, 2
	sw	a2, -36(s0)
	sw	a1, -32(s0)
	lw	a1, -40(s0)
	lw	a2, -36(s0)
	lw	a3, -32(s0)
	sw	a3, -48(s0)
	sw	a2, -52(s0)
	sw	a1, -56(s0)
	sw	a0, -60(s0)
	j	.LBB0_1
.LBB0_1:                                # %block1
                                        # =>This Loop Header: Depth=1
                                        #     Child Loop BB0_3 Depth 2
                                        #       Child Loop BB0_14 Depth 3
	lw	a1, -16(s0)
	lw	a0, -60(s0)
	bgeu	a0, a1, .LBB0_17
	j	.LBB0_2
.LBB0_2:                                # %block2
                                        #   in Loop: Header=BB0_1 Depth=1
	mv	a1, sp
	addi	a0, a1, -16
	sw	a0, -68(s0)                     # 4-byte Folded Spill
	mv	sp, a0
	li	a0, 0
	sw	a0, -16(a1)
	mv	a0, sp
	mv	sp, a0
	j	.LBB0_3
.LBB0_3:                                # %block4
                                        #   Parent Loop BB0_1 Depth=1
                                        # =>  This Loop Header: Depth=2
                                        #       Child Loop BB0_14 Depth 3
	lw	a0, -68(s0)                     # 4-byte Folded Reload
	lw	a1, -16(s0)
	lw	a0, 0(a0)
	bgeu	a0, a1, .LBB0_16
	j	.LBB0_4
.LBB0_4:                                # %block5
                                        #   in Loop: Header=BB0_3 Depth=2
	mv	a0, sp
	addi	a0, a0, -16
	sw	a0, -76(s0)                     # 4-byte Folded Spill
	mv	sp, a0
	mv	a0, sp
	addi	a0, a0, -16
	sw	a0, -72(s0)                     # 4-byte Folded Spill
	mv	sp, a0
	j	.LBB0_5
.LBB0_5:                                # %blockinline1_entry
                                        #   in Loop: Header=BB0_3 Depth=2
	lw	a1, -72(s0)                     # 4-byte Folded Reload
	mv	a0, sp
	addi	a2, a0, -16
	mv	sp, a2
	addi	a2, s0, -24
	sw	a2, -16(a0)
	lw	a3, -16(a0)
	lw	a2, 0(a3)
	slli	a4, a2, 13
	xor	a2, a2, a4
	sw	a2, 0(a3)
	lw	a3, -16(a0)
	lw	a2, 0(a3)
	srli	a4, a2, 17
	xor	a2, a2, a4
	sw	a2, 0(a3)
	lw	a3, -16(a0)
	lw	a2, 0(a3)
	slli	a4, a2, 5
	xor	a2, a2, a4
	sw	a2, 0(a3)
	lw	a0, -16(a0)
	lw	a0, 0(a0)
	sw	a0, 0(a1)
	j	.LBB0_6
.LBB0_6:                                # %blockretinline1
                                        #   in Loop: Header=BB0_3 Depth=2
	lw	a0, -68(s0)                     # 4-byte Folded Reload
	lw	a2, -76(s0)                     # 4-byte Folded Reload
	lw	a1, -72(s0)                     # 4-byte Folded Reload
	lw	a1, 0(a1)
	sw	a1, 0(a2)
	mv	a2, sp
	addi	a3, a2, -16
	sw	a3, -84(s0)                     # 4-byte Folded Spill
	mv	sp, a3
	sw	a1, -16(a2)
	lw	a1, 0(a0)
	lw	a0, -60(s0)
	mv	a2, sp
	addi	a2, a2, -16
	sw	a2, -80(s0)                     # 4-byte Folded Spill
	mv	sp, a2
	bne	a0, a1, .LBB0_8
	j	.LBB0_7
.LBB0_7:                                # %block7
                                        #   in Loop: Header=BB0_3 Depth=2
	lw	a1, -80(s0)                     # 4-byte Folded Reload
	li	a0, 0
	sw	a0, 0(a1)
	j	.LBB0_12
.LBB0_8:                                # %block8
                                        #   in Loop: Header=BB0_3 Depth=2
	lw	a0, -84(s0)                     # 4-byte Folded Reload
	lw	a0, 0(a0)
	lui	a1, 838861
	addi	a1, a1, -819
	mul	a1, a0, a1
	mv	a0, sp
	addi	a0, a0, -16
	sw	a0, -88(s0)                     # 4-byte Folded Spill
	mv	sp, a0
	lui	a0, 209715
	addi	a0, a0, 819
	bltu	a0, a1, .LBB0_10
	j	.LBB0_9
.LBB0_9:                                # %block10
                                        #   in Loop: Header=BB0_3 Depth=2
	lw	a1, -88(s0)                     # 4-byte Folded Reload
	lui	a0, 244
	addi	a0, a0, 576
	sw	a0, 0(a1)
	j	.LBB0_11
.LBB0_10:                               # %block11
                                        #   in Loop: Header=BB0_3 Depth=2
	lw	a1, -88(s0)                     # 4-byte Folded Reload
	lw	a0, -84(s0)                     # 4-byte Folded Reload
	lw	a0, 0(a0)
	lui	a2, 335544
	addi	a2, a2, 1311
	mulhu	a2, a0, a2
	srli	a2, a2, 5
	li	a3, 100
	mul	a2, a2, a3
	sub	a0, a0, a2
	addi	a0, a0, 1
	sw	a0, 0(a1)
	j	.LBB0_11
.LBB0_11:                               # %block12
                                        #   in Loop: Header=BB0_3 Depth=2
	lw	a1, -80(s0)                     # 4-byte Folded Reload
	lw	a0, -88(s0)                     # 4-byte Folded Reload
	lw	a0, 0(a0)
	sw	a0, 0(a1)
	j	.LBB0_12
.LBB0_12:                               # %block9
                                        #   in Loop: Header=BB0_3 Depth=2
	lw	a0, -80(s0)                     # 4-byte Folded Reload
	lw	a0, 0(a0)
	mv	a1, sp
	addi	a2, a1, -16
	mv	sp, a2
	sw	a0, -16(a1)
	addi	a0, s0, -52
	sw	a0, -112(s0)                    # 4-byte Folded Spill
	addi	a0, s0, -48
	sw	a0, -108(s0)                    # 4-byte Folded Spill
	lw	a0, -56(s0)
	sw	a0, -104(s0)                    # 4-byte Folded Spill
	lw	a1, -16(a1)
	sw	a1, -100(s0)                    # 4-byte Folded Spill
	addi	a1, a0, 1
	sw	a1, -56(s0)
	lw	a1, -52(s0)
	sw	a1, -96(s0)                     # 4-byte Folded Spill
	lw	a2, -48(s0)
	sw	a2, -92(s0)                     # 4-byte Folded Spill
	bne	a0, a1, .LBB0_15
	j	.LBB0_13
.LBB0_13:                               # %block13
                                        #   in Loop: Header=BB0_3 Depth=2
	lw	a0, -96(s0)                     # 4-byte Folded Reload
	add	a0, a0, a0
	sw	a0, -124(s0)                    # 4-byte Folded Spill
	slli	a0, a0, 2
	li	a1, 4
	call	__rx_alloc
	lw	a3, -108(s0)                    # 4-byte Folded Reload
	lw	a1, -112(s0)                    # 4-byte Folded Reload
	mv	a2, a0
	lw	a0, -124(s0)                    # 4-byte Folded Reload
	mv	a4, a2
	sw	a4, -120(s0)                    # 4-byte Folded Spill
	sw	a2, 0(a3)
	sw	a0, 0(a1)
	mv	a1, sp
	addi	a0, a1, -16
	sw	a0, -116(s0)                    # 4-byte Folded Spill
	mv	sp, a0
	li	a0, 0
	sw	a0, -16(a1)
	j	.LBB0_14
.LBB0_14:                               # %block15
                                        #   Parent Loop BB0_1 Depth=1
                                        #     Parent Loop BB0_3 Depth=2
                                        # =>    This Inner Loop Header: Depth=3
	lw	a1, -104(s0)                    # 4-byte Folded Reload
	lw	a2, -116(s0)                    # 4-byte Folded Reload
	lw	a4, -120(s0)                    # 4-byte Folded Reload
	lw	a3, -92(s0)                     # 4-byte Folded Reload
	lw	a0, 0(a2)
	slli	a5, a0, 2
	add	a3, a3, a5
	lw	a3, 0(a3)
	add	a4, a4, a5
	sw	a3, 0(a4)
	addi	a0, a0, 1
	sw	a0, 0(a2)
	bne	a0, a1, .LBB0_14
	j	.LBB0_15
.LBB0_15:                               # %block14
                                        #   in Loop: Header=BB0_3 Depth=2
	lw	a1, -68(s0)                     # 4-byte Folded Reload
	lw	a0, -100(s0)                    # 4-byte Folded Reload
	lw	a3, -104(s0)                    # 4-byte Folded Reload
	lw	a2, -108(s0)                    # 4-byte Folded Reload
	lw	a2, 0(a2)
	slli	a3, a3, 2
	add	a2, a2, a3
	sw	a0, 0(a2)
	lw	a0, 0(a1)
	addi	a0, a0, 1
	sw	a0, 0(a1)
	j	.LBB0_3
.LBB0_16:                               # %block6
                                        #   in Loop: Header=BB0_1 Depth=1
	lw	a0, -60(s0)
	addi	a0, a0, 1
	sw	a0, -60(s0)
	j	.LBB0_1
.LBB0_17:                               # %block3
	mv	a1, sp
	addi	a0, a1, -16
	sw	a0, -128(s0)                    # 4-byte Folded Spill
	mv	sp, a0
	li	a0, 0
	sw	a0, -16(a1)
	mv	a0, sp
	mv	sp, a0
	j	.LBB0_18
.LBB0_18:                               # %block16
                                        # =>This Loop Header: Depth=1
                                        #     Child Loop BB0_20 Depth 2
                                        #       Child Loop BB0_22 Depth 3
	lw	a0, -128(s0)                    # 4-byte Folded Reload
	lw	a1, -16(s0)
	lw	a0, 0(a0)
	bgeu	a0, a1, .LBB0_28
	j	.LBB0_19
.LBB0_19:                               # %block17
                                        #   in Loop: Header=BB0_18 Depth=1
	li	a0, 0
	sw	a0, -60(s0)
	mv	a0, sp
	mv	sp, a0
	j	.LBB0_20
.LBB0_20:                               # %block19
                                        #   Parent Loop BB0_18 Depth=1
                                        # =>  This Loop Header: Depth=2
                                        #       Child Loop BB0_22 Depth 3
	lw	a1, -16(s0)
	lw	a0, -60(s0)
	bgeu	a0, a1, .LBB0_27
	j	.LBB0_21
.LBB0_21:                               # %block20
                                        #   in Loop: Header=BB0_20 Depth=2
	mv	a1, sp
	addi	a0, a1, -16
	sw	a0, -132(s0)                    # 4-byte Folded Spill
	mv	sp, a0
	li	a0, 0
	sw	a0, -16(a1)
	mv	a0, sp
	mv	sp, a0
	j	.LBB0_22
.LBB0_22:                               # %block22
                                        #   Parent Loop BB0_18 Depth=1
                                        #     Parent Loop BB0_20 Depth=2
                                        # =>    This Inner Loop Header: Depth=3
	lw	a0, -132(s0)                    # 4-byte Folded Reload
	lw	a1, -16(s0)
	lw	a0, 0(a0)
	bgeu	a0, a1, .LBB0_26
	j	.LBB0_23
.LBB0_23:                               # %block23
                                        #   in Loop: Header=BB0_22 Depth=3
	lw	a3, -132(s0)                    # 4-byte Folded Reload
	lw	a2, -128(s0)                    # 4-byte Folded Reload
	lw	a1, -48(s0)
	lw	a0, -60(s0)
	lw	a4, -16(s0)
	mul	a0, a0, a4
	lw	a2, 0(a2)
	add	a0, a0, a2
	slli	a0, a0, 2
	add	a0, a1, a0
	lw	a0, 0(a0)
	mul	a2, a2, a4
	lw	a4, 0(a3)
	add	a2, a2, a4
	slli	a2, a2, 2
	add	a1, a1, a2
	lw	a1, 0(a1)
	add	a1, a0, a1
	mv	a0, sp
	addi	a2, a0, -16
	sw	a2, -136(s0)                    # 4-byte Folded Spill
	mv	sp, a2
	sw	a1, -16(a0)
	lw	a1, -48(s0)
	lw	a2, -60(s0)
	lw	a4, -16(s0)
	mul	a2, a2, a4
	lw	a3, 0(a3)
	add	a2, a2, a3
	slli	a2, a2, 2
	add	a1, a1, a2
	lw	a1, 0(a1)
	lw	a0, -16(a0)
	bge	a0, a1, .LBB0_25
	j	.LBB0_24
.LBB0_24:                               # %block25
                                        #   in Loop: Header=BB0_22 Depth=3
	lw	a3, -132(s0)                    # 4-byte Folded Reload
	lw	a0, -136(s0)                    # 4-byte Folded Reload
	lw	a0, 0(a0)
	lw	a1, -48(s0)
	lw	a2, -60(s0)
	lw	a4, -16(s0)
	mul	a2, a2, a4
	lw	a3, 0(a3)
	add	a2, a2, a3
	slli	a2, a2, 2
	add	a1, a1, a2
	sw	a0, 0(a1)
	j	.LBB0_25
.LBB0_25:                               # %block26
                                        #   in Loop: Header=BB0_22 Depth=3
	lw	a1, -132(s0)                    # 4-byte Folded Reload
	lw	a0, 0(a1)
	addi	a0, a0, 1
	sw	a0, 0(a1)
	j	.LBB0_22
.LBB0_26:                               # %block24
                                        #   in Loop: Header=BB0_20 Depth=2
	lw	a0, -60(s0)
	addi	a0, a0, 1
	sw	a0, -60(s0)
	j	.LBB0_20
.LBB0_27:                               # %block21
                                        #   in Loop: Header=BB0_18 Depth=1
	lw	a1, -128(s0)                    # 4-byte Folded Reload
	lw	a0, 0(a1)
	addi	a0, a0, 1
	sw	a0, 0(a1)
	j	.LBB0_18
.LBB0_28:                               # %block18
	mv	a0, sp
	addi	a0, a0, -16
	sw	a0, -144(s0)                    # 4-byte Folded Spill
	mv	sp, a0
	mv	a0, sp
	addi	a0, a0, -16
	sw	a0, -140(s0)                    # 4-byte Folded Spill
	mv	sp, a0
	j	.LBB0_29
.LBB0_29:                               # %blockinline2_entry
	mv	a1, sp
	addi	a0, a1, -16
	sw	a0, -156(s0)                    # 4-byte Folded Spill
	mv	sp, a0
	addi	a0, s0, -56
	sw	a0, -16(a1)
	mv	a1, sp
	addi	a0, a1, -16
	sw	a0, -152(s0)                    # 4-byte Folded Spill
	mv	sp, a0
	lui	a0, 528842
	addi	a0, a0, -571
	sw	a0, -16(a1)
	mv	a1, sp
	addi	a0, a1, -16
	sw	a0, -148(s0)                    # 4-byte Folded Spill
	mv	sp, a0
	li	a0, 0
	sw	a0, -16(a1)
	mv	a0, sp
	mv	sp, a0
	j	.LBB0_30
.LBB0_30:                               # %blockinline2_block1
                                        # =>This Inner Loop Header: Depth=1
	lw	a0, -148(s0)                    # 4-byte Folded Reload
	lw	a1, -156(s0)                    # 4-byte Folded Reload
	lw	a1, 0(a1)
	lw	a1, 0(a1)
	lw	a0, 0(a0)
	bgeu	a0, a1, .LBB0_32
	j	.LBB0_31
.LBB0_31:                               # %blockinline2_block2
                                        #   in Loop: Header=BB0_30 Depth=1
	lw	a1, -148(s0)                    # 4-byte Folded Reload
	lw	a2, -152(s0)                    # 4-byte Folded Reload
	lw	a3, -156(s0)                    # 4-byte Folded Reload
	lw	a0, 0(a2)
	lw	a3, 0(a3)
	lw	a4, 0(a1)
	lw	a3, 8(a3)
	slli	a4, a4, 2
	add	a3, a3, a4
	lw	a3, 0(a3)
	xor	a0, a0, a3
	lui	a3, 4096
	addi	a3, a3, 403
	mul	a0, a0, a3
	sw	a0, 0(a2)
	lw	a0, 0(a1)
	addi	a0, a0, 1
	sw	a0, 0(a1)
	j	.LBB0_30
.LBB0_32:                               # %blockinline2_block3
	lw	a1, -140(s0)                    # 4-byte Folded Reload
	lw	a0, -152(s0)                    # 4-byte Folded Reload
	lw	a0, 0(a0)
	sw	a0, 0(a1)
	j	.LBB0_33
.LBB0_33:                               # %blockretinline2
	lw	a1, -144(s0)                    # 4-byte Folded Reload
	lw	a0, -140(s0)                    # 4-byte Folded Reload
	lw	a0, 0(a0)
	sw	a0, 0(a1)
	call	println_i32
	lw	a1, -48(s0)
	lw	a0, -16(s0)
	slli	a0, a0, 2
	add	a0, a0, a1
	lw	a0, -4(a0)
	call	println_i32
	addi	sp, s0, -160
	.cfi_def_cfa sp, 160
	lw	ra, 156(sp)                     # 4-byte Folded Reload
	lw	s0, 152(sp)                     # 4-byte Folded Reload
	.cfi_restore ra
	.cfi_restore s0
	addi	sp, sp, 160
	.cfi_def_cfa_offset 0
	ret
.Lfunc_end0:
	.size	rx_source_main, .Lfunc_end0-rx_source_main
	.cfi_endproc
                                        # -- End function
	.globl	main                            # -- Begin function main
	.p2align	2
	.type	main,@function
main:                                   # @main
	.cfi_startproc
# %bb.0:
	addi	sp, sp, -16
	.cfi_def_cfa_offset 16
	sw	ra, 12(sp)                      # 4-byte Folded Spill
	.cfi_offset ra, -4
	call	rx_source_main
	li	a0, 0
	lw	ra, 12(sp)                      # 4-byte Folded Reload
	.cfi_restore ra
	addi	sp, sp, 16
	.cfi_def_cfa_offset 0
	ret
.Lfunc_end1:
	.size	main, .Lfunc_end1-main
	.cfi_endproc
                                        # -- End function
	.section	".note.GNU-stack","",@progbits
