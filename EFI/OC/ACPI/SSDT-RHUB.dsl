/*
 * Intel ACPI Component Architecture
 * AML/ASL+ Disassembler version 20260930 (64-bit version)
 * Copyright (c) 2000 - 2026 Intel Corporation
 * 
 * Disassembling to symbolic ASL+ operators
 *
 * Disassembly of /Users/miyamoto/ASUS-PRIME-Z690-P/EFI/OC/ACPI/SSDT-RHUB.aml
 *
 * Original Table Header:
 *     Signature        "SSDT"
 *     Length           0x00000145 (325)
 *     Revision         0x02
 *     Checksum         0xE7
 *     OEM ID           "DRTNIA"
 *     OEM Table ID     "RhubOff"
 *     OEM Revision     0x00001000 (4096)
 *     Compiler ID      "INTL"
 *     Compiler Version 0x20260930 (539363632)
 */
DefinitionBlock ("", "SSDT", 2, "DRTNIA", "RhubOff", 0x00001000)
{
    External (_SB_.PC00.XHC1.RHUB, DeviceObj)
    External (_SB_.PC00.XHC_.RHUB, DeviceObj)
    External (_SB_.PC00.XHCI.RHUB, DeviceObj)

    If (CondRefOf (\_SB.PC00.XHC.RHUB))
    {
        Scope (_SB.PC00.XHC.RHUB)
        {
            Method (_STA, 0, NotSerialized)  // _STA: Status
            {
                If (_OSI ("Darwin"))
                {
                    Return (Zero)
                }
                Else
                {
                    Return (0x0F)
                }
            }
        }
    }

    If (CondRefOf (\_SB.PC00.XHCI.RHUB))
    {
        Scope (_SB.PC00.XHCI.RHUB)
        {
            Method (_STA, 0, NotSerialized)  // _STA: Status
            {
                If (_OSI ("Darwin"))
                {
                    Return (Zero)
                }
                Else
                {
                    Return (0x0F)
                }
            }
        }
    }

    If (CondRefOf (\_SB.PC00.XHC1.RHUB))
    {
        Scope (_SB.PC00.XHC1.RHUB)
        {
            Method (_STA, 0, NotSerialized)  // _STA: Status
            {
                If (_OSI ("Darwin"))
                {
                    Return (Zero)
                }
                Else
                {
                    Return (0x0F)
                }
            }
        }
    }
}

