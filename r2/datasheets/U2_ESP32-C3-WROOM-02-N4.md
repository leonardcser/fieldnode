# ESP32-C3-WROOM-02 ESP32-C3-WROOM-02U

# Datasheet Version 1.7

2.4 GHz Wi-Fi (802.11b/g/n) and Bluetooth® 5 module Built around ESP32-C3 series of SoCs, RISC-V single-core microprocessor Flash up to 16 MB 15 GPIOs

On-board PCB antenna or external antenna connector

ESP32-C3-WROOM-02 ESP32-C3-WROOM-02U

# 1 Module Overview

#### <span id="page-1-1"></span>Note:

<span id="page-1-0"></span>Check the link or the QR code to make sure that you use the latest version of this document: https://www.espressif.com/documentation/esp32-c3-wroom-02\_datasheet\_en.pdf

# 1.1 [Features](https://www.espressif.com/documentation/esp32-c3-wroom-02_datasheet_en.pdf)

### <span id="page-1-2"></span>CPU and On-Chip Memory

- *•* ESP32-C3 embedded, 32-bit RISC-V single-core processor, up to 160 MHz
- *•* 384 KB ROM
- *•* 400 KB SRAM (16 KB for cache)
- *•* 8 KB SRAM in RTC

### Wi-Fi

- *•* IEEE 802.11b/g/n-compliant
- *•* Center frequency range of operating channel: 2412 ~ 2484 MHz
- *•* Supports 20 MHz, 40 MHz bandwidth in 2.4 GHz band
- *•* 1T1R mode with data rate up to 150 Mbps
- *•* Wi-Fi Multimedia (WMM)
- *•* TX/RX A-MPDU, TX/RX A-MSDU
- *•* Immediate Block ACK
- *•* Fragmentation and defragmentation
- *•* Transmit opportunity (TXOP)
- *•* Automatic Beacon monitoring (hardware TSF)
- *•* 4 × virtual Wi-Fi interfaces
- *•* Simultaneous support for Infrastructure BSS in Station mode, SoftAP mode, Station + SoftAP mode, and promiscuous mode *Note that when ESP32-C3 series scans in Station mode, the SoftAP channel will change along with the Station channel*
- *•* 802.11mc FTM

### Bluetooth®

- *•* Bluetooth LE: Bluetooth 5, Bluetooth mesh
- *•* Speed: 125 Kbps, 500 Kbps, 1 Mbps, 2 Mbps
- *•* Advertising extensions
- *•* Multiple advertisement sets
- *•* Channel selection algorithm #2
- *•* Internal co-existence mechanism between Wi-Fi and Bluetooth to share the same antenna

### Peripherals

- *•* Up to 15 GPIOs
  - 3 strapping GPIOs
- *•* SPI, UART, I2C, I2S, remote control peripheral, LED PWM controller, general DMA controller, TWAI® controller (compatible with ISO 11898-1, i.e. CAN Specification 2.0), USB Serial/JTAG controller, temperature sensor, SAR ADC, general-purpose timers, watchdog timers

#### Note:

\* Please refer to *ESP32-C3 Series Datasheet* for detailed information about the module peripherals.

### Integrated Components on Module

- *•* 40 MHz crystal oscillator
- *•* SPI flash

#### Antenna Options

*•* ESP32-C3-WROOM-02: On-board PCB antenna

*•* ESP32-C3-WROOM-02U: External antenna via a connector Certification

*•* RF certification: See certificates

*•* Green certification: RoHS/REACH

#### Operating Conditions

*•* Operating voltage/Power supply: 3.0 ~ 3.6 V

*•* Operating ambient temperature:

– 85 °C version module: –40 ~ 85 °C

– 105 °C version module: –40 ~ 105 °C

# Test

*•* HTOL/HTSL/uHAST/TCT/ESD/Latch-up

### 1.2 Series Comparison

<span id="page-2-0"></span>ESP32-C3-WROOM-02 and ESP32-C3-WROOM-02U are two general-purpose Wi-Fi and Bluetooth LE modules. The rich set of peripherals and high performance make the two modules an ideal choice for smart homes, industrial automation, health care, consumer electronics, etc.

ESP32-C3-WROOM-02 and ESP32-C3-WROOM-02U both feature an external SPI flash. ESP32-C3-WROOM-02 comes with a on-board PCB antenna. ESP32-C3-WROOM-02U comes with a connector for an external antenna.

A wide selection of module variants are available as shown in Table 1-1 and 1-2.

Table 1-1. ESP32-C3-WROOM-02 (ANT) Series Comparison1

|                      |                 | Table 1-1. ESP32-C3-WROOM-02 (ANT) Series Comparison1 |               |       |
|----------------------|-----------------|-------------------------------------------------------|---------------|-------|
| Part Number          | Flash4, 7       | Ambient Temp.2                                        | Embedded      | Size3 |
|                      |                 | (°C)                                                  | Chip Revision | (mm)  |
| ESP32-C3-WROOM-02-N4 | 4 MB (Quad SPI) | –40 ∼ 85                                              | v0.4          |       |

<sup>1</sup> This table shares the same notes presented in Table 1-2 below.

Table 1-2. ESP32-C3-WROOM-02U (CONN) Series Comparison

<span id="page-3-0"></span>

|             |           | Table 1-2. ESP32-C3-WROOM-02U (CONN) Series Comparison |               |       |
|-------------|-----------|--------------------------------------------------------|---------------|-------|
|             |           |                                                        |               |       |
| Part Number | Flash4, 7 | Ambient Temp.2                                         | Embedded      | Size3 |
|             |           | (°C)                                                   | Chip Revision | (mm)  |

<sup>2</sup> Ambient temperature specifies the recommended temperature range of the environment immediately outside the Espressif module.

Both ESP32-C3-WROOM-02 and ESP32-C3-WROOM-02U has two operating ambient temperature options: –40 *∼* 85 °C variants and –40 *∼* 105 °C variants, all embedded with [the ESP32-](https://espressif.com/en/contact-us/sales-questions)C3 chip.

#### Note:

For more information on ESP32-C3, please refer to *ESP32-C3 Series Datasheet*.

For chip revision identification, ESP-IDF release that supports a specific chip revision, and other information on chip revisions, please refer to *ESP32-C3 Series SoC Errata* > Section *Chip Revision*.

# 1.3 Application[s](https://docs.espressif.com/projects/esp-chip-errata/en/latest/esp32c3/index.html#errata-chip-rev)

- <span id="page-3-1"></span>*•* Smart Home
- *•* Industrial Automation
- *•* Health Care
- *•* Consumer Electronics
- *•* Smart Agriculture

- *•* POS Machines
- *•* Service Robot
- *•* Audio Devices
- *•* Generic Low-power IoT Sensor Hubs
- *•* Generic Low-power IoT Data Loggers

<sup>3</sup> For details, refer to Section 10.1 *Module Dimensions*.

<sup>4</sup> All modules can be equipped with 16 MB flash. If needed, please contact our business team. For specifications, refer to Section 6.5 *Memory Specifications*.

<sup>5</sup> Customized version operati[ng a](#page-34-0)t –40 *<sup>∼</sup>* [105 °C is ava](#page-34-0)ilable. For details, please contact our sales team.

<sup>6</sup> All chip revisions have the same SRAM size, but chip revision v1.1 hasa[round 10 KB more available s](https://espressif.com/en/contact-us/sales-questions)pace for users than chip revision v0.[4. Chip revision v1.1 depends](#page-23-0) on specific ESP-IDF versions, as detailed in Compatibility Advisory for ESP32-C3 Chip Revision v1.1. For how to identify chip revisions, please refer to *ESP32-C3 Series SoC Errata*.

<sup>7</sup> By default, the SPI flash on the module operates at a maximum clock frequency of 80 MHz and does [not support the auto suspend feature. If you have a re](https://www.espressif.com/sites/default/files/advisory_downloads/ar2024-009_en.pdf)quirement for a higher flash clock frequency of 12[0 MHz or if you need the flas](https://docs.espressif.com/projects/esp-chip-errata/en/latest/esp32c3/index.html)h auto suspend feature, please contact us.

# Contents

|            | Contents                          |                                     |  |
|------------|-----------------------------------|-------------------------------------|--|
|            |                                   |                                     |  |
|            |                                   |                                     |  |
| 1<br>1.1   | Features                          | Module Overview                     |  |
| 1.2<br>1.3 | Series Comparison<br>Applications |                                     |  |
|            |                                   |                                     |  |
| 2          | Block Diagram                     |                                     |  |
| 3          | Pin Definitions                   |                                     |  |
| 3.1        | Pin Layout                        |                                     |  |
| 3.2        | Pin Description                   |                                     |  |
| 4          |                                   | Boot Configurations                 |  |
| 4.1        | Chip Boot Mode Control            |                                     |  |
| 4.2<br>4.3 | Chip Power-up and Reset           | ROM Messages Printing Control       |  |
|            |                                   |                                     |  |
| 5          | Peripherals                       |                                     |  |
| 5.1        | Peripheral Overview               |                                     |  |
| 5.2        | Peripheral Description<br>5.2.1   | Connectivity Interface              |  |
|            | 5.2.1.1                           | UART Controller                     |  |
|            | 5.2.1.2                           | SPI Controller                      |  |
|            | 5.2.1.3                           | I2C Controller                      |  |
|            | 5.2.1.4                           | I2S Controller                      |  |
|            | 5.2.1.5                           | USB Serial/JTAG Controller          |  |
|            | 5.2.1.6                           | Two-wire Automotive Interface       |  |
|            | 5.2.1.7                           | LED PWM Controller                  |  |
|            | 5.2.1.8                           | Remote Control Peripheral           |  |
|            | 5.2.2<br>5.2.2.1                  | Analog Signal Processing<br>SAR ADC |  |
|            | 5.2.2.2                           | Temperature Sensor                  |  |
| 6          |                                   | Electrical Characteristics          |  |
| 6.1        | Absolute Maximum Ratings          |                                     |  |
| 6.2        |                                   | Recommended Operating Conditions    |  |
| 6.3        |                                   | DC Characteristics (3.3 V, 25 °C)   |  |
| 6.4        |                                   | Current Consumption Characteristics |  |
|            | 6.4.1                             | Current Consumption in Active Mode  |  |
| 6.5        | 6.4.2<br>Memory Specifications    | Current Consumption in Other Modes  |  |
| 7          |                                   | RF Characteristics                  |  |
|            |                                   |                                     |  |

| Contents                           | 7.1.1<br>7.1.2 | Wi-Fi RF Transmitter (TX) Characteristics<br>Wi-Fi RF Receiver (RX) Characteristics                                            |  |
|------------------------------------|----------------|--------------------------------------------------------------------------------------------------------------------------------|--|
| 7.2                                | 7.2.1          | Bluetooth 5 (LE) Radio<br>Bluetooth LE RF Transmitter (TX) Characteristics                                                     |  |
| 8                                  | 7.2.2          | Bluetooth LE RF Receiver (RX) Characteristics<br>Module Schematics                                                             |  |
| 9<br>10                            |                | Peripheral Schematics<br>Physical Dimensions                                                                                   |  |
| 10.1<br>10.2<br>11                 |                | Module Dimensions<br>Dimensions of External Antenna Connector<br>PCB Layout Recommendations                                    |  |
| 11.1<br>11.2<br>12<br>12.1<br>12.2 |                | PCB Land Pattern<br>Module Placement for PCB Design<br>Product Handling<br>Storage Conditions<br>Electrostatic Discharge (ESD) |  |
| 12.3<br>12.4                       |                | Reflow Profile<br>Ultrasonic Vibration                                                                                         |  |
|                                    |                | Datasheet Versioning                                                                                                           |  |
|                                    |                | Related Documentation and Resources                                                                                            |  |

# List of Tables

|            | List of Tables                                                                                             |  |
|------------|------------------------------------------------------------------------------------------------------------|--|
|            |                                                                                                            |  |
| 1-1        | ESP32-C3-WROOM-02 (ANT) Series Comparison1                                                                 |  |
| 1-2        | ESP32-C3-WROOM-02U (CONN) Series Comparison                                                                |  |
| 3-1        | Pin Definitions                                                                                            |  |
| 4-1        | Default Configuration of Strapping Pins                                                                    |  |
| 4-2        | Description of Timing Parameters for the Strapping Pins                                                    |  |
| 4-3        | Chip Boot Mode Control                                                                                     |  |
| 4-4<br>4-5 | UART0 ROM Message Printing Control<br>USB Serial/JTAG ROM Message Printing Control                         |  |
| 4-6        | Description of Timing Parameters for Power-up and Reset                                                    |  |
| 6-1        | Absolute Maximum Ratings                                                                                   |  |
| 6-2        | Recommended Operating Conditions                                                                           |  |
| 6-3        | DC Characteristics (3.3 V, 25 °C)                                                                          |  |
| 6-4        | Current Consumption for Wi-Fi (2.4 GHz) in Active Mode                                                     |  |
| 6-5        | Current Consumption in Modem-sleep Mode                                                                    |  |
| 6-6        | Current Consumption in Low-Power Modes                                                                     |  |
| 6-7        | Flash Specifications                                                                                       |  |
| 7-1        | Wi-Fi RF Characteristics                                                                                   |  |
| 7-2        | TX Power with Spectral Mask and EVM Meeting 802.11 Standards                                               |  |
| 7-3        | TX EVM Test1                                                                                               |  |
| 7-4        | RX Sensitivity                                                                                             |  |
| 7-5        | Maximum RX Level                                                                                           |  |
| 7-6        | RX Adjacent Channel Rejection                                                                              |  |
| 7-7        | Bluetooth LE RF Characteristics                                                                            |  |
| 7-8<br>7-9 | Bluetooth LE - Transmitter Characteristics - 1 Mbps<br>Bluetooth LE - Transmitter Characteristics - 2 Mbps |  |
|            | 7-10 Bluetooth LE - Transmitter Characteristics - 125 Kbps                                                 |  |
| 7-11       | Bluetooth LE - Transmitter Characteristics - 500 Kbps                                                      |  |
| 7-12       | Bluetooth LE - Receiver Characteristics - 1 Mbps                                                           |  |
| 7-13       | Bluetooth LE - Receiver Characteristics - 2 Mbps                                                           |  |
| 7-14       | Bluetooth LE - Receiver Characteristics - 125 Kbps                                                         |  |

# List of Figures

<span id="page-7-0"></span>

|     | List of Figures                                                     |  |
|-----|---------------------------------------------------------------------|--|
|     |                                                                     |  |
| 2-1 | ESP32-C3-WROOM-02 Block Diagram                                     |  |
| 2-2 | ESP32-C3-WROOM-02U Block Diagram                                    |  |
| 4-1 | Visualization of Timing Parameters for the Strapping Pins           |  |
| 4-2 | Visualization of Timing Parameters for Power-up and Reset           |  |
| 8-1 | ESP32-C3-WROOM-02 Schematics                                        |  |
| 8-2 | ESP32-C3-WROOM-02U Schematics                                       |  |
| 9-1 | Peripheral Schematics<br>10-1 ESP32-C3-WROOM-02 Physical Dimensions |  |
|     | 10-2 ESP32-C3-WROOM-02U Physical Dimensions                         |  |
|     | 10-3 Dimensions of External Antenna Connector                       |  |
|     |                                                                     |  |

# 2 Block Diagram

<span id="page-8-0"></span>Figure 2-1. ESP32-C3-WROOM-02 Block Diagram

<span id="page-8-1"></span>Figure 2-2. ESP32-C3-WROOM-O2U Block Diagram

# 3 Pin Definitions

# <span id="page-9-0"></span>3.1 Pin Layout

<span id="page-9-1"></span>The pin diagram below shows the approximate location of pins on the module. For the actual diagram drawn to scale, please refer to Figure 10.1 *Module Dimensions*.

#### Note A:

The zone marked with dotted lines is the antenna keepout zone. The pin diagram is applicable to ESP32-C3-WROOM-02 and ESP32-C3-WROOM-02U, but the latter has no antenna keepout zone.

To learn more about the keepout zone for module's antenna on the base board, please refer to ESP32-C3 Hardware Design Guidelines > Section General Principles of PCB Layout for Modules.

# 3.2 Pin Description

<span id="page-9-2"></span>The module has 19 pins. See pin definitions in Table 3-1 Pin Definitions.

For peripheral pin configurations, please refer to Section 5.2 Peripheral Description.

Table 3-1. Pin Definitions

| Name | No. | Type <sup>1</sup> | Function     |
|------|-----|-------------------|--------------|
| 3V3  | 1   | P                 | Power supply |

Cont'd on next page

Table 3-1 – cont'd from previous page

|            |        |                | Table 3-1 – cont'd from previous page      |
|------------|--------|----------------|--------------------------------------------|
| Name       | No.    | Type1          | Function                                   |
| EN         | 2      | I              | High: on, enables the chip.                |
|            |        |                | Low: off, the chip powers off.             |
|            |        |                | Note: Do not leave the EN pin floating.    |
| IO4        | 3      | I/O/T          | GPIO4, ADC1_CH4, FSPIHD, MTMS              |
| IO5        | 4      | I/O/T          | GPIO5, ADC2_CH0, FSPIWP, MTDI              |
| IO6<br>IO7 | 5<br>6 | I/O/T<br>I/O/T | GPIO6, FSPICLK, MTCK<br>GPIO7, FSPID, MTDO |
| IO8        | 7      | I/O/T          | GPIO8                                      |
| IO9        | 8      | I/O/T          | GPIO9                                      |
| GND        | 9,19   | P              | Ground                                     |
| IO10       | 10     | I/O/T          | GPIO10, FSPICS0                            |
| RXD        | 11     | I/O/T          | GPIO20, U0RXD                              |
| TXD        | 12     | I/O/T          | GPIO21, U0TXD                              |
| IO18       | 13     | I/O/T          | GPIO18, USB_D                              |
| IO19       | 14     | I/O/T          | GPIO19, USB_D+                             |
| IO3        | 15     | I/O/T          | GPIO3, ADC1_CH3                            |
| IO2        | 16     | I/O/T          | GPIO2, ADC1_CH2, FSPIQ                     |

<span id="page-10-0"></span><sup>1</sup> P: power supply; I: input; O: output; T: high impedance.

# 4 Boot Configurations

#### Note:

The content below is excerpted from *ESP32-C3 Series Datasheet* > Chapter *Boot Configurations*. For the strapping pin mapping between the chip and modules, please refer to Chapter 8 *Module Schematics*.

The chip allows for configuring the f[ollowing boot parameters t](https://espressif.com/documentation/esp32-c3_datasheet_en.pdf#cd-pins-strap)hro[ugh strapping pins](#page-31-0) and eFuse parameters at power-up or a hardware reset, without microcontroller interactio[n.](#page-31-0)

### *•* Chip boot mode

– Strapping pins: GPIO2, GPIO8, and GPIO9

### *•* ROM message printing

– Strapping pin: GPIO8

– eFuse parameters: EFUSE\_UART\_PRINT\_CONTROL and EFUSE\_USB\_PRINT\_CHANNEL

The default values of all the above eFuse parameters are 0, which means that they are not burnt. Given that eFuse is one-time programmable, once programmed to 1, it can never be reverted to 0. For how to program eFuse parameters, please refer to *ESP32-C3 Technical Reference Manual* > Chapter *eFuse Controller*.

The default values of the strapping pins, namely the logic levels, are determined by pins' internal weak pull-up/pull-down resistors at reset if the pins are not connected to any circuit, or connected to an external high-impedance circuit.

Table 4-1. Default Configuration of Strapping Pins

|                        | Table 4-1. Default Configuration of Strapping Pins |                |
|------------------------|----------------------------------------------------|----------------|
|                        |                                                    |                |
| Strapping Pin<br>GPIO2 | Default Configuration<br>Floating                  | Bit Value<br>– |
|                        |                                                    |                |

<span id="page-11-0"></span>To change the bit values, the strapping pins should be connected to external pull-down/pull-up resistances. If the ESP32-C3 is used as a device by a host MCU, the strapping pin voltage levels can also be controlled by the host MCU.

All strapping pins have latches. At Chip Reset, the latches sample the bit values of their respective strapping pins and store them until the chip is powered down or shut down. The states of latches cannot be changed in any other way. It makes the strapping pin values available during the entire chip operation, and the pins are freed up to be used as regular IO pins after reset. For details on Chip Reset, see *ESP32-C3 Technical Reference Manual* > Chapter *Reset and Clock*.

The timing of signals connected to the strapping pins should adhere to the *setup time* and *hold time* specifications in Table 4-2 and Figure 4-1.

Table 4-2. Description of Timing Parameters for the Strapping Pins

<span id="page-12-1"></span>

|           | Table 4-2. Description of Timing Parameters for the Strapping Pins  |          |
|-----------|---------------------------------------------------------------------|----------|
|           |                                                                     |          |
| Parameter | Description                                                         | Min (ms) |
| tSU       | Setup time is the time reserved for the power rails to stabilize be |          |
|           | fore the CHIP_EN pin is pulled high to activate the chip.           |          |

<span id="page-12-3"></span>Figure 4-1. Visualization of Timing Parameters for the Strapping Pins

# 4.1 Chip Boot Mode Control

<span id="page-12-2"></span><span id="page-12-0"></span>GPIO2, GPIO8, and GPIO9 control the boot mode after the reset is released. See Table 4-3 *Chip Boot Mode Control*.

Table 4-3. Chip Boot Mode Control

| Table 4-3. Chip Boot Mode Control |         |           |       |
|-----------------------------------|---------|-----------|-------|
| Boot Mode                         | GPIO2 2 | GPIO8     | GPIO9 |
| SPI boot mode                     | 1       | Any value | 1     |

<sup>1</sup> Bold marks the default value and configuration.

- *•* USB-Serial-JTAG Download Boot
- *•* UART Download Boot

In SPI Boot mode, the ROM bootloader loads and executes the program from SPI flash to boot the system.

<sup>2</sup> GPIO2 actually does not determine SPI Boot and Joint Download Boot mode, but it is recommended to pull this pin up due to glitches.

<sup>3</sup> Joint Download Boot mode supports the following download methods:

In Joint Download Boot mode, users can download binary files into flash using UART0 or USB interface. It is also possible to download binary files into SRAM and execute it from SRAM.

In addition to SPI Boot and Joint Download Boot modes, ESP32-C3 also supports SPI Download Boot mode. For details, please see *ESP32-C3 Technical Reference Manual* > Chapter *Chip Boot Control*.

# 4.2 ROM Messages Printing Control

<span id="page-13-0"></span>During the boot proce[ss, the messages by the ROM code can](https://espressif.com/documentation/esp32-c3_technical_reference_manual_en.pdf#bootctrl) be printed to:

- *•* (Default) UART0 and USB Serial/JTAG controller
- *•* UART0
- *•* USB Serial/JTAG controller

Disabled

<span id="page-13-2"></span>EFUSE\_UART\_PRINT\_CONTROL and GPIO8 control ROM messages printing to UART0 as shown in Table 4-4 *UART0 ROM Message Printing Control*.

[UART0 ROM Code P](#page-13-2)rinting EFUSE\_UART\_PRINT\_CONTROL GPIO8 Enabled 0 Ignored 1 0 2 1 1 1

2 0 3 Ignored

Table 4-4. UART0 ROM Message Printing Control

EFUSE\_USB\_PRINT\_CHANNEL controls the printing to USB Serial/JTAG controller as shown in Table 4-5 *USB Serial/JTAG ROM Message Printing Control*.

Table 4-5. USB Serial/JTAG ROM Message Printing Control

<span id="page-13-3"></span>

| USB Serial/JTAG   |                             |                         |
|-------------------|-----------------------------|-------------------------|
| ROM Code Printing | EFUSE_DIS_USB_SERIAL_JTAG 2 | EFUSE_USB_PRINT_CHANNEL |
| Enabled           | 0                           | 0                       |
|                   | 0                           | 1                       |

<sup>1</sup> Bold marks the default value and configuration.

# 4.3 Chip Power-up and Reset

<span id="page-13-1"></span>Once the power is supplied to the chip, its power rails need a short time to stabilize. After that, CHIP\_EN – the pin used for power-up and reset – is pulled high to activate the chip. For information on CHIP\_EN as well as power-up and reset timing, see Figure 4-2 and Table 4-6.

<sup>1</sup> Bold marks the default value and configuration.

<sup>2</sup> EFUSE\_DIS\_USB\_SERIAL\_JTAG controls whether to disable USB Serial/JTAG.

<span id="page-14-1"></span>Figure 4-2. Visualization of Timing Parameters for Power-up and Reset

Table 4-6. Description of Timing Parameters for Power-up and Reset

<span id="page-14-0"></span>

|           | Table 4-6. Description of Timing Parameters for Power-up and Reset         |          |  |  |  |
|-----------|----------------------------------------------------------------------------|----------|--|--|--|
| Parameter | Description                                                                |          |  |  |  |
|           | Time<br>reserved<br>for<br>the<br>power<br>rails<br>of<br>VDDA,<br>VDD3P3, | Min (µs) |  |  |  |
| tST BL    | VDD3P3_RTC, and VDD3P3_CPU to stabilize before the CHIP_EN                 |          |  |  |  |
|           | pin is pulled high to activate the chip                                    |          |  |  |  |

# 5 Peripherals

# <span id="page-15-0"></span>5.1 Peripheral Overview

<span id="page-15-1"></span>ESP32-C3 integrates a rich set of peripherals including SPI, UART, I2C, I2S, remote control peripheral, LED PWM controller, TWAI® controller, USB Serial/JTAG controller, temperature sensor, SAR ADC

To learn more about on-chip components, please refer to *ESP32-C3 Series Datasheet* > Section *Functional Description*.

#### Note:

The content below is sourced from *ESP32-C3 Series Datasheet* > Section *[Peripherals](https://espressif.com/documentation/esp32-c3_datasheet_en.pdf#cd-func-descr)*. Some information may not be applicable to ESP32-C3-WROOM-02 and ESP32-C3-WROOM-02U as not all the IO signals are exposed on the module. To learn more about peripheral signals, please refer to *ESP32-C3 Technical Reference Manual* > Section *Peripheral Signal List*.

# 5.2 Peripheral Description

<span id="page-15-2"></span>This section describes the chip's peripheral capabilities, covering connectivity interfaces and on-chip sensors that extend its functionality.

### 5.2.1 Connectivity Interface

<span id="page-15-3"></span>This subsection describes the connectivity interfaces on the chip that enable communication and interaction with external devices and networks.

#### 5.2.1.1 UART Controller

<span id="page-15-4"></span>ESP32-C3 has two UART interfaces, i.e. UART0 and UART1, which support IrDA and asynchronous communication (RS232 and RS485) at a speed of up to 5 Mbps. The UART controller provides hardware flow control (CTS and RTS signals) and software flow control (XON and XOFF). Both UART interfaces connect to GDMA via UHCI0, and can be accessed by the GDMA controller or directly by the CPU.

For details, see *ESP32-C3 Technical Reference Manual* > Chapter *UART Controller (UART, LP\_UART)*.

#### Pin Assignment

The pins conne[cted to transmit and receive signals \(U0](https://espressif.com/documentation/esp32-c3_technical_reference_manual_en.pdf#uart)TXD and U0RXD) for UART0 are multiplexed with GPIO21 ~ GPIO20 via IO MUX. Other signals can be routed to any GPIOs via the GPIO matrix.

For more information about the pin assignment, see *ESP32-C3 Series Datasheet* > Section *IO Pins* and *ESP32-C3 Technical Reference Manual* > Chapter *IO MUX and GPIO Matrix*.

#### 5.2.1.2 SPI Controller

<span id="page-15-5"></span>[ESP32-C3 has the following SPI interfac](https://espressif.com/documentation/esp32-c3_technical_reference_manual_en.pdf#iomux)es:

- *•* SPI0 used by ESP32-C3's GDMA controller and cache to access in-package or off-package flash
- *•* SPI1 used by the CPU to access in-package or off-package flash

*•* SPI2 is a general purpose SPI controller with access to a DMA channel allocated by the GDMA controller

### Features of SPI0 and SPI1

- *•* Supports Single SPI, Dual SPI, and Quad SPI, QPI modes
- *•* Configurable clock frequency with a maximum of 120 MHz in Single Transfer Rate (STR) mode
- *•* Data transmission is in bytes

#### Features of SPI2

- *•* Supports operation as a master or slave
- *•* Connects to a DMA channel allocated by the GDMA controller
- *•* Supports Single SPI, Dual SPI, and Quad SPI, QPI
- *•* Configurable clock polarity (CPOL) and phase (CPHA)
- *•* Configurable clock frequency
- *•* Data transmission is in bytes
- *•* Configurable read and write data bit order: most-significant bit (MSB) first, or least-significant bit (LSB) first
- *•* As a master
  - Supports 2-line full-duplex communication with clock frequency up to 80 MHz
  - Supports 1-, 2-, 4-line half-duplex communication with clock frequency up to 80 MHz
  - Provides six SPI\_CS pins for connection with six independent SPI slaves
  - Configurable CS setup time and hold time
- *•* As a slave
  - Supports 2-line full-duplex communication with clock frequency up to 60 MHz
  - Supports 1-, 2-, 4-line half-duplex communication with clock frequency up to 60 MHz

For details, see *ESP32-C3 Technical Reference Manual* > Chapter *SPI Controller (SPI)*.

#### Pin Assignment

For SPI0/1, the [pins are multiplexed with GPIO12 ~ GPIO](https://espressif.com/documentation/esp32-c3_technical_reference_manual_en.pdf#spi)17 via the IO MUX.

For SPI2, the pins are multiplexed with GPIO2, GPIO4 ~ GPIO7, GPIO10, and JTAG interface via the IO MUX.

For more information about the pin assignment, see *ESP32-C3 Series Datasheet* > Section *IO Pins* and *ESP32-C3 Technical Reference Manual* > Chapter *IO MUX and GPIO Matrix*.

### 5.2.1.3 I2C Controller

<span id="page-16-0"></span>[ESP32-C3 has an I2C bus interface whic](https://espressif.com/documentation/esp32-c3_technical_reference_manual_en.pdf#iomux)h is used for I2C master mode or slave mode, depending on your configuration. The I2C interface supports:

- *•* standard mode (100 Kbit/s)
- *•* fast mode (400 Kbit/s)
- *•* up to 800 Kbit/s (constrained by SCL and SDA pull-up strength)
- *•* 7-bit and 10-bit addressing mode
- *•* double addressing mode
- *•* 7-bit broadcast address

For details, see *ESP32-C3 Technical Reference Manual* > Chapter *I2C Controller (I2C)*.

#### Pin Assignment

The pins for I2[C can be chosen from any GPIOs via the](https://espressif.com/documentation/esp32-c3_technical_reference_manual_en.pdf#i2c) GPIO Matrix.

For more information about the pin assignment, see *ESP32-C3 Series Datasheet* > Section *IO Pins* and *ESP32-C3 Technical Reference Manual* > Chapter *IO MUX and GPIO Matrix*.

### 5.2.1.4 I2S Controller

<span id="page-17-0"></span>[ESP32-C3 includes a standard I2S interf](https://espressif.com/documentation/esp32-c3_technical_reference_manual_en.pdf#iomux)ace. This interface can operate as a master or a slave in full-duplex mode or half-duplex mode, and can be configured for 8-bit, 16-bit, 24-bit, or 32-bit serial communication. BCK clock frequency, from 10 kHz up to 40 MHz, is supported.

The I2S interface connects to the GDMA controller. The interface supports TDM PCM, TDM MSB alignment, TDM standard, and PDM standard.

For details, see *ESP32-C3 Technical Reference Manual* > Chapter *I2S Controller (I2S)*.

#### Pin Assignment

The pins for th[e I2S Controller can be chosen from any](https://espressif.com/documentation/esp32-c3_technical_reference_manual_en.pdf#i2s) GPIOs via the GPIO Matrix.

For more information about the pin assignment, see *ESP32-C3 Series Datasheet* > Section *IO Pins* and *ESP32-C3 Technical Reference Manual* > Chapter *IO MUX and GPIO Matrix*.

#### 5.2.1.5 USB Serial/JTAG Controller

<span id="page-17-1"></span>[ESP32-C3 integrates a USB Serial/JTAG](https://espressif.com/documentation/esp32-c3_technical_reference_manual_en.pdf#iomux) controller. This controller has the following features:

- *•* CDC-ACM virtual serial port and JTAG adapter functionality
- *•* USB 2.0 full speed compliant, capable of up to 12 Mbit/s transfer speed (Note that this controller does not support the faster 480 Mbit/s high-speed transfer mode)
- *•* programming in-package/off-package flash
- *•* CPU debugging with compact JTAG instructions
- *•* a full-speed USB PHY integrated in the chip

For details, see *ESP32-C3 Technical Reference Manual* > Chapter *USB Serial/JTAG Controller (USB\_SERIAL\_JTAG)*.

#### Pin Assignment

The pins for the USB Serial/JTAG Controller are multiplexed with GPIO18 ~ GPIO19.

For more information about the pin assignment, see *ESP32-C3 Series Datasheet* > Section *IO Pins* and *ESP32-C3 Technical Reference Manual* > Chapter *IO MUX and GPIO Matrix*.

#### 5.2.1.6 Two-wire Automotive Interface

<span id="page-18-0"></span>[ESP32-C3 has a TWAI](https://espressif.com/documentation/esp32-c3_technical_reference_manual_en.pdf#iomux)® controller with the following features:

- *•* compatible with ISO 11898-1 protocol (CAN Specification 2.0)
- *•* standard frame format (11-bit ID) and extended frame format (29-bit ID)
- *•* bit rates from 1 Kbit/s to 1 Mbit/s
- *•* multiple modes of operation: Normal, Listen Only, and Self-Test (no acknowledgment required)
- *•* 64-byte receive FIFO
- *•* acceptance filter (single and dual filter modes)
- *•* error detection and handling: error counters, configurable error interrupt threshold, error code capture, arbitration lost capture

For details, see *ESP32-C3 Technical Reference Manual* > Chapter *Two-wire Automotive Interface*.

#### Pin Assignment

The pins for th[e Two-wire Automotive Interface can be c](https://espressif.com/documentation/esp32-c3_technical_reference_manual_en.pdf#twai)hosen from any GPIOs via the GPIO Matrix.

For more information about the pin assignment, see *ESP32-C3 Series Datasheet* > Section *IO Pins* and *ESP32-C3 Technical Reference Manual* > Chapter *IO MUX and GPIO Matrix*.

#### 5.2.1.7 LED PWM Controller

<span id="page-18-1"></span>[The LED PWM controller can generate in](https://espressif.com/documentation/esp32-c3_technical_reference_manual_en.pdf#iomux)dependent digital waveform on six channels. The LED PWM controller:

- *•* Can generate digital waveform with configurable periods and duty cycle. The resolution of duty cycle can be up to 14 bits.
- *•* Has multiple clock sources, including APB clock and external main crystal clock.
- *•* Can operate when the CPU is in Light-sleep mode.
- *•* Supports gradual increase or decrease of duty cycle, which is useful for the LED RGB color-gradient generator.

For details, see *ESP32-C3 Technical Reference Manual* > Chapter *LED PWM Controller*.

#### Pin Assignment

The pins for th[e LED PWM Controller can be chosen fro](https://espressif.com/documentation/esp32-c3_technical_reference_manual_en.pdf#ledpwm)m any GPIOs via the GPIO Matrix.

<span id="page-18-2"></span>For more information about the pin assignment, see *ESP32-C3 Series Datasheet* > Section *IO Pins* and *ESP32-C3 Technical Reference Manual* > Chapter *IO MUX and GPIO Matrix*.

### 5.2.1.8 Remote Control Peripheral

The Remote Control Peripheral (RMT) supports two channels of infrared remote transmission and two channels of infrared remote reception. By controlling pulse waveform through software, it supports various infrared and other single wire protocols. All four channels share a 192 × 32-bit memory block to store transmit or receive waveform.

For more details, see *ESP32-C3 Technical Reference Manual* > Chapter *Remote Control Peripheral (RMT)*.

#### Pin Assignment

The pins for the Remote Control Peripheral can be chosen from any GPIOs via the GPIO Matrix.

For more information about the pin assignment, see *ESP32-C3 Series Datasheet* > Section *IO Pins* and *ESP32-C3 Technical Reference Manual* > Chapter *IO MUX and GPIO Matrix*.

#### 5.2.2 Analog Signal Processing

<span id="page-19-0"></span>[This subsection describes components](https://espressif.com/documentation/esp32-c3_technical_reference_manual_en.pdf#iomux) on the chip that sense and process real-world data.

#### 5.2.2.1 SAR ADC

<span id="page-19-1"></span>ESP32-C3 integrates two 12-bit SAR ADCs.

- *•* ADC1 supports measurements on 5 channels, and is factory-calibrated.
- *•* ADC2 supports measurements on 1 channel, and is not factory-calibrated.

#### Note:

ADC2 of some chip revisions is not operable. For details, please refer to ESP32-C3 Series SoC Errata.

For more details, see *ESP32-C3 Technical Reference Manual* > Chapter *[On-Chip Sensors and Analo](https://espressif.com/sites/default/files/documentation/esp32-c3_errata_en.pdf)g Signal Processing*.

#### Pin Assignment

The pins for the SAR ADC are multiplexed with GPIO0 ~ GPIO5, JTAG interface, SPI2 interface, and pins for external crystal or oscillator.

For more information about the pin assignment, see *ESP32-C3 Series Datasheet* > Section *IO Pins* and *ESP32-C3 Technical Reference Manual* > Chapter *IO MUX and GPIO Matrix*.

#### 5.2.2.2 Temperature Sensor

<span id="page-19-2"></span>[The temperature sensor generates a vo](https://espressif.com/documentation/esp32-c3_technical_reference_manual_en.pdf#iomux)ltage that varies with temperature. The voltage is internally converted via an ADC into a digital value.

The temperature sensor has a range of –40 °C to 125 °C. It is designed primarily to sense the temperature changes inside the chip. The temperature value depends on factors like microcontroller clock frequency or I/O load. Generally, the chip's internal temperature is higher than the operating ambient temperature.

<span id="page-20-0"></span>

| 5<br>Peripherals                                                                                      |    |                                              |
|-------------------------------------------------------------------------------------------------------|----|----------------------------------------------|
|                                                                                                       |    |                                              |
| For more details, see ESP32-C3 Technical Reference Manual > Chapter On-Chip Sensors and Analog Signal |    |                                              |
|                                                                                                       |    |                                              |
| Processing.                                                                                           |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
|                                                                                                       |    |                                              |
| Espressif Systems                                                                                     | 21 | ESP32-C3-WROOM-02 & WROOM-02U Datasheet v1.7 |

# 6 Electrical Characteristics

# 6.1 Absolute Maximum Ratings

<span id="page-21-0"></span>Stresses above those listed in Table 6-1 *Absolute Maximum Ratings* may cause permanent damage to the device. These are stress ratings only and functional operation of the device at these or any other conditions beyond those indicated under Table 6-2 *Recommended Operating Conditions* is not implied. Exposure to absolute-maximum-rated conditions [for extended periods may affec](#page-21-3)t device reliability.

[Table 6-1. Absolute Maximum Ratings](#page-3-0)

|        | Table 6-1. Absolute Maximum Ratings |     |     |      |
|--------|-------------------------------------|-----|-----|------|
| Symbol | Parameter                           | Min | Max | Unit |

# <span id="page-21-3"></span><span id="page-21-1"></span>6.2 Recommended Operating Conditions

Table 6-2. Recommended Operating Conditions

|        | Table 6-2. Recommended Operating Conditions |     |     |     |     |        |
|--------|---------------------------------------------|-----|-----|-----|-----|--------|
|        |                                             |     |     |     |     |        |
| Symbol | Parameter                                   |     | Min | Typ | Max | Unit   |
| VDD33  | Power supply voltage                        | 3.0 | 3.3 | 3.6 | V   |        |
| IV DD  | Current delivered by external power supply  |     | 0.5 |     | —   | —<br>A |

# 6.3 DC Characteristics (3.3 V, 25 °C)

Table 6-3. DC Characteristics (3.3 V, 25 °C)

<span id="page-21-4"></span><span id="page-21-2"></span>

|             | Table 6-3. DC Characteristics (3.3 V, 25 °C)                       |              |         |                   |                    |
|-------------|--------------------------------------------------------------------|--------------|---------|-------------------|--------------------|
| Parameter   | Description                                                        | Min          | Typ     | Max               | Unit               |
| CIN         | Pin capacitance                                                    | —            |         | 2                 | —<br>pF            |
| VIH         | High-level input voltage                                           | 0.75 × VDD 1 |         | VDD 1 + 0.3<br>—  | V                  |
| VIL         | Low-level input voltage                                            | –0.3         |         | 0.25 × VDD 1<br>— | V                  |
| IIH         | High-level input current                                           | —            |         | —                 | 50<br>nA           |
| IIL         | Low-level input current                                            | —            |         | —                 | 50<br>nA           |
| 2<br>VOH    | High-level output voltage                                          | 0.8 × VDD 1  |         | —                 | —<br>V             |
| 2<br>VOL    | Low-level output voltage                                           | —            |         | 0.1 × VDD 1<br>—  | V                  |
| IOH         | High-level source current (VDD 1 = 3.3 V,                          | —            |         | 40                | —<br>mA            |
|             | VOH<br>>= 2.64 V, PAD_DRIVER = 3)                                  |              |         |                   |                    |
| IOL         | Low-level sink current (VDD 1 = 3.3 V, VOL<br>=                    | —            |         | 28                | —<br>mA            |
|             | 0.495 V, PAD_DRIVER = 3)                                           |              |         |                   |                    |
| RP U<br>RPD | Internal weak pull-up resistor<br>Internal weak pull-down resistor | —            |         | 45                | kΩ<br>—<br>kΩ<br>— |
|             | Chip reset release voltage CHIP_EN voltage                         |              | —<br>45 |                   |                    |
| VIH_nRST    | is within the specified range)                                     | 0.75 × VDD 1 |         | VDD 1 + 0.3<br>—  | V                  |

| $V_{IL\_nRST}$ | Chip reset voltage (CHIP_EN voltage is within the specified range) | -0.3 | _ | 0.25 × VDD <sup>1</sup> | V |
|----------------|--------------------------------------------------------------------|------|---|-------------------------|---|
|----------------|--------------------------------------------------------------------|------|---|-------------------------|---|

<sup>&</sup>lt;sup>1</sup> VDD – voltage from a power pin of a respective power domain.

# 6.4 Current Consumption Characteristics

#### <span id="page-22-0"></span>6.4.1 Current Consumption in Active Mode

The current consumption measurements are taken with a 3.3 V supply at 25 °C ambient temperature.

<span id="page-22-1"></span>TX current consumption is rated at a 100% duty cycle.

RX current consumption is rated when the peripherals are disabled and the CPU idle.

Table 6-4. Current Consumption for Wi-Fi (2.4 GHz) in Active Mode

<span id="page-22-3"></span>

| Work mode           | Description |                                | Peak (mA) |
|---------------------|-------------|--------------------------------|-----------|
|                     |             | 802.11b, 1 Mbps, @20.5 dBm     | 345       |
|                     | TX          | 802.11g, 54 Mbps, @18 dBm      | 285       |
| Active (DE working) | RX          | 802.11n, HT20, MCS7, @17.5 dBm | 280       |
| Active (RF working) |             | 802.11n, HT40, MCS7, @17 dBm   | 280       |
|                     |             | 802.11b/g/n, HT20              | 82        |
|                     |             | 802.11n, HT40                  | 84        |

#### Note:

The content below is excerpted from Section Power Consumption in Other Modes in ESP32-C3 Series Datasheet.

### 6.4.2 Current Consumption in Other Modes

Table 6-5. Current Consumption in Modem-sleep Mode

<span id="page-22-4"></span><span id="page-22-2"></span>

|                            | CPU Frequency                   |                | Тур                    |                           |  |
|----------------------------|---------------------------------|----------------|------------------------|---------------------------|--|
| Mode                       | (MHz)                           | Description    | All Peripherals Clocks | All Peripherals Clocks    |  |
|                            |                                 |                | Disabled (mA)          | Enabled (mA) <sup>1</sup> |  |
|                            | dem-sleep <sup>2</sup> ,3<br>80 | CPU is running | 23                     | 28                        |  |
| Modem-sleep <sup>2</sup> , |                                 | CPU is idle    | 16                     | 21                        |  |
|                            |                                 | CPU is running | 17                     | 22                        |  |
|                            |                                 | CPU is idle    | 13                     | 18                        |  |

<sup>&</sup>lt;sup>1</sup> In practice, the current consumption might be different depending on which peripherals are enabled.

 $<sup>^{2}</sup>$   $\mathrm{V}_{OH}$  and  $\mathrm{V}_{OL}$  are measured using high-impedance load.

<sup>&</sup>lt;sup>2</sup> In Modem-sleep mode, Wi-Fi is clock gated.

<sup>&</sup>lt;sup>3</sup> In Modem-sleep mode, the consumption might be higher when accessing flash. For a flash rated at 80 Mbit/s, in SPI 2-line mode the consumption is 10 mA.

Table 6-6. Current Consumption in Low-Power Modes

<span id="page-23-1"></span>

|      | Table 6-6. Current Consumption in Low-Power Modes |          |
|------|---------------------------------------------------|----------|
|      |                                                   |          |
| Mode | Description                                       | Typ (µA) |

# 6.5 Memory Specifications

<span id="page-23-0"></span>The data below is sourced from the memory vendor datasheet. These values are guaranteed through design and/or characterization but are not fully tested in production. Devices are shipped with the memory erased.

Table 6-7. Flash Specifications

<span id="page-23-2"></span>

|           | Table 6-7. Flash Specifications                    |         |      |               |             |
|-----------|----------------------------------------------------|---------|------|---------------|-------------|
| Parameter | Description                                        | Min     | Typ  | Max           | Unit        |
|           | Power supply voltage (1.8 V)                       | 1.65    | 1.80 | 2.00          | V           |
| VCC       | Power supply voltage (3.3 V)                       | 2.7     | 3.3  | 3.6           | V           |
| FC        | Maximum clock frequency                            | 80      |      | —             | —<br>MHz    |
| —         | Program/erase cycles                               | 100,000 |      | —             | —<br>cycles |
| TRET      | Data retention time                                | 20      |      | —             | —<br>years  |
| TP P      | Page program time                                  | —       | 0.8  |               | 5<br>ms     |
| TSE       | Sector erase time (4 KB)                           | —       | 70   | 500           | ms          |
| TBE1      | Block erase time (32 KB)                           | —       | 0.2  |               | 2<br>s      |
| TBE2      | Block erase time (64 KB)                           | —       | 0.3  |               | 3<br>s      |
| TCE       | Chip erase time (16 Mb)<br>Chip erase time (32 Mb) | —<br>—  | 20   | 7<br>20<br>60 | s<br>s      |
|           | Chip erase time (64 Mb)                            | —       | 25   | 100           | s           |
|           | Chip erase time (128 Mb)                           | —       | 60   | 200           | s           |

# 7 RF Characteristics

This section contains tables with RF characteristics of the Espressif product.

<span id="page-24-0"></span>The RF data is measured at the antenna port, where RF cable is connected, including the front-end loss. The external antennas used for the tests on the modules with external antenna connectors have an impedance of 50 Ω.

Devices should operate in the center frequency range allocated by regional regulatory authorities. The target center frequency range and the target transmit power are configurable by software. See ESP RF Test Tool and Test Guide for instructions.

Unless otherwise stated, the RF tests are conducted with a 3.3 V (±5%) supply at 25 ºC ambient temperature.

# 7.1 Wi-Fi Radio

Table 7-1. Wi-Fi RF Characteristics

| Table 7-1. Wi-Fi RF Characteristics |             |  |
|-------------------------------------|-------------|--|
|                                     |             |  |
| Name                                | Description |  |

#### <span id="page-24-1"></span>7.1.1 Wi-Fi RF Transmitter (TX) Characteristics

Table 7-2. TX Power with Spectral Mask and EVM Meeting 802.11 Standards

| Table 7-2. TX Power with Spectral Mask and EVM Meeting 802.11 Standards |       |       |       |
|-------------------------------------------------------------------------|-------|-------|-------|
|                                                                         | Min   | Typ   | Max   |
| Rate                                                                    | (dBm) | (dBm) | (dBm) |
| 802.11b, 1 Mbps                                                         | —     | 20.5  | —     |
| 802.11b, 11 Mbps                                                        | —     | 20.5  | —     |
| 802.11g, 6 Mbps                                                         | —     | 20.0  | —     |
| 802.11g, 54 Mbps                                                        | —     | 18.0  | —     |
| 802.11n, HT20, MCS0                                                     | —     | 19.0  | —     |
| 802.11n, HT20, MCS7                                                     | —     | 17.5  | —     |
| 802.11n, HT40, MCS0                                                     | —     | 18.5  | —     |

Table 7-3. TX EVM Test1

| Rate                                                    | Min    | Typ            | Limit     |
|---------------------------------------------------------|--------|----------------|-----------|
|                                                         | (dB)   | (dB)           | (dB)      |
| 802.11b, 1 Mbps, @20.5 dBm                              | —      | –24.5          | –10       |
| 802.11b, 11 Mbps, @20.5 dBm<br>802.11g, 6 Mbps, @20 dBm | —<br>— | –25.0<br>–23.0 | –10<br>–5 |
|                                                         |        |                |           |

Cont'd on next page

Table 7-3 – cont'd from previous page

| Table 7-3 – cont'd from previous page |      |       |       |
|---------------------------------------|------|-------|-------|
| Rate                                  | Min  | Typ   | Limit |
|                                       | (dB) | (dB)  | (dB)  |
| 802.11n, HT20, MCS0, @19 dBm          | —    | –23.5 | –5    |

<sup>1</sup> EVM is measured at the corresponding typical TX power provided in Table 7-2 *TX Power with Spectral Mask and EVM Meeting 802.11 Standards* above.

### 7.1.2 Wi-Fi RF Receiver ([RX\) Characteristics](#page-3-0)

<span id="page-25-0"></span>For RX tests, the PER ([packet erro](#page-3-0)r rate) limit is 8% for 802.11b, and 10% for 802.11g/n/ax.

Table 7-4. RX Sensitivity

| Table 7-4. RX Sensitivity                  |        |                |        |
|--------------------------------------------|--------|----------------|--------|
| Rate                                       | Min    | Typ            | Max    |
|                                            | (dBm)  | (dBm)          | (dBm)  |
| 802.11b, 1 Mbps                            | —      | –98.0          | —      |
| 802.11b, 2 Mbps                            | —      | –96.0          | —      |
| 802.11b, 5.5 Mbps                          | —      | –93.0          | —      |
| 802.11b, 11 Mbps                           | —      | –88.6          | —      |
| 802.11g, 6 Mbps                            | —      | –93.0          | —      |
| 802.11g, 9 Mbps<br>802.11g, 12 Mbps        | —<br>— | –92.0<br>–90.8 | —<br>— |
| 802.11g, 18 Mbps                           | —      | –88.4          | —      |
| 802.11g, 24 Mbps                           | —      | –85.4          | —      |
| 802.11g, 36 Mbps                           | —      | –82.0          | —      |
| 802.11g, 48 Mbps                           | —      | –78.0          | —      |
| 802.11g, 54 Mbps                           | —      | –76.4          | —      |
| 802.11n, HT20, MCS0                        | —      | –93.0          | —      |
| 802.11n, HT20, MCS1                        | —      | –90.8          | —      |
| 802.11n, HT20, MCS2                        | —      | –88.2          | —      |
| 802.11n, HT20, MCS3                        | —      | –84.6          | —      |
| 802.11n, HT20, MCS4                        | —      | –81.4          | —      |
| 802.11n, HT20, MCS5                        | —      | –77.4          | —      |
| 802.11n, HT20, MCS6                        | —      | –75.4          | —      |
| 802.11n, HT20, MCS7                        | —      | –74.4          | —      |
| 802.11n, HT40, MCS0                        | —      | –90.0          | —      |
| 802.11n, HT40, MCS1<br>802.11n, HT40, MCS2 | —<br>— | –87.6<br>–84.8 | —<br>— |
| 802.11n, HT40, MCS3                        | —      | –81.8          | —      |
| 802.11n, HT40, MCS4                        | —      | –78.4          | —      |
| 802.11n, HT40, MCS5                        | —      | –74.4          | —      |

Cont'd on next page

Table 7-4 – cont'd from previous page

| Table 7-4 – cont'd from previous page |     |     |     |
|---------------------------------------|-----|-----|-----|
|                                       | Min | Typ | Max |

Table 7-5. Maximum RX Level

| Table 7-5. Maximum RX Level |       |       |        |
|-----------------------------|-------|-------|--------|
|                             | Min   | Typ   | Max    |
| Rate                        | (dBm) | (dBm) | (dBm)  |
| 802.11b, 1 Mbps             | —     |       | 5<br>— |
| 802.11b, 11 Mbps            | —     |       | 5<br>— |
| 802.11g, 6 Mbps             | —     |       | 5<br>— |
| 802.11g, 54 Mbps            | —     |       | 0<br>— |
| 802.11n, HT20, MCS0         | —     |       | 5<br>— |
| 802.11n, HT20, MCS7         | —     |       | 0<br>— |

Table 7-6. RX Adjacent Channel Rejection

| Table 7-6. RX Adjacent Channel Rejection |        |          |        |
|------------------------------------------|--------|----------|--------|
|                                          |        |          |        |
| Rate                                     | Min    | Typ      | Max    |
|                                          | (dB)   | (dB)     | (dB)   |
| 802.11b, 1 Mbps                          | —      | 35       | —      |
| 802.11b, 11 Mbps<br>802.11g, 6 Mbps      | —<br>— | 35<br>31 | —<br>— |
| 802.11g, 54 Mbps                         | —      | 20       | —      |
| 802.11n, HT20, MCS0                      | —      | 31       | —      |
| 802.11n, HT20, MCS7                      | —      | 16       | —      |
| 802.11n, HT40, MCS0                      | —      | 25       | —      |

# <span id="page-26-0"></span>7.2 Bluetooth 5 (LE) Radio

Table 7-7. Bluetooth LE RF Characteristics

| Name                                        | Description     |
|---------------------------------------------|-----------------|
| Center frequency range of operating channel | 2402 ~ 2480 MHz |

### 7.2.1 Bluetooth LE RF Transmitter (TX) Characteristics

Table 7-8. Bluetooth LE - Transmitter Characteristics - 1 Mbps

<span id="page-27-1"></span><span id="page-27-0"></span>

|                            | Table 7-8. Bluetooth LE - Transmitter Characteristics - 1 Mbps |        |                  |     |                      |
|----------------------------|----------------------------------------------------------------|--------|------------------|-----|----------------------|
|                            |                                                                |        |                  |     |                      |
| Parameter                  | Description                                                    | Min    | Typ              | Max | Unit                 |
|                            | F = F0 ± 2 MHz                                                 | —      | –37.62           |     | —<br>dBm             |
| In-band emissions          | F = F0 ± 3 MHz                                                 | —      | –41.95           |     | —<br>dBm             |
|                            | F = F0 ± > 3 MHz                                               | —      | –44.48           |     | —<br>dBm             |
| Modulation characteristics | ∆ f1avg<br>∆ f2max                                             | —<br>— | 245.00<br>208.00 |     | —<br>kHz<br>—<br>kHz |
|                            | ∆ f2avg/∆ f1avg                                                | —      | 0.93             |     | —<br>—               |
| Carrier frequency offset   | —                                                              | —      | –9.00            |     | —<br>kHz             |
|                            | f0<br>− fn n=2,<br>3, 4,k                                      | —      | 1.17             |     | —<br>kHz             |

Table 7-9. Bluetooth LE - Transmitter Characteristics - 2 Mbps

<span id="page-27-2"></span>

|                            | Table 7-9. Bluetooth LE - Transmitter Characteristics - 2 Mbps |        |               |     |                      |
|----------------------------|----------------------------------------------------------------|--------|---------------|-----|----------------------|
|                            |                                                                |        |               |     |                      |
| Parameter                  | Description                                                    | Min    | Typ           | Max | Unit                 |
|                            | F = F0 ± 4 MHz                                                 | —      | –43.55        |     | —<br>dBm             |
| In-band emissions          | F = F0 ± 5 MHz                                                 | —      | –45.26        |     | —<br>dBm             |
|                            | F = F0 ± > 5 MHz                                               | —      | –47.00        |     | —<br>dBm             |
|                            | ∆ f1avg                                                        | —      | 497.00        |     | —<br>kHz             |
| Modulation characteristics | ∆ f2max                                                        | —      | 398.00        |     | —<br>kHz             |
|                            | ∆ f2avg/∆ f1avg                                                | —      | 0.95          |     | —<br>—               |
| Carrier frequency offset   | —                                                              | —<br>— | –9.00<br>0.46 |     | —<br>kHz<br>—<br>kHz |
| Carrier frequency drift    | f0<br>− fn n=2,<br>3, 4,k                                      |        |               |     |                      |

Table 7-10. Bluetooth LE - Transmitter Characteristics - 125 Kbps

<span id="page-27-3"></span>

|                            | Table 7-10. Bluetooth LE - Transmitter Characteristics - 125 Kbps |     |        |     |          |
|----------------------------|-------------------------------------------------------------------|-----|--------|-----|----------|
| Parameter                  | Description                                                       | Min | Typ    | Max | Unit     |
|                            | F = F0 ± 2 MHz                                                    | —   | –37.90 |     | —<br>dBm |
| In-band emissions          | F = F0 ± 3 MHz                                                    | —   | –41.00 |     | —<br>dBm |
|                            | F = F0 ± > 3 MHz                                                  | —   | –42.50 |     | —<br>dBm |
| Modulation characteristics | ∆ f1avg                                                           | —   | 252.00 |     | —<br>kHz |
|                            | ∆ f1max                                                           | —   | 200.00 |     | —<br>kHz |
| Carrier frequency offset   | —                                                                 | —   | –13.70 |     | —<br>kHz |
|                            | f0<br>− fn n=1,<br>2, 3,k                                         | —   | 1.52   |     | —<br>kHz |
| Carrier frequency drift    | f0<br>− f3                                                        | —   | 0.65   |     | —<br>kHz |

Table 7-11. Bluetooth LE - Transmitter Characteristics - 500 Kbps

<span id="page-28-1"></span>

|                            | Table 7-11. Bluetooth LE - Transmitter Characteristics - 500 Kbps |     |        |     |          |
|----------------------------|-------------------------------------------------------------------|-----|--------|-----|----------|
|                            |                                                                   |     |        |     |          |
| Parameter                  | Description                                                       | Min | Typ    | Max | Unit     |
|                            | F = F0 ± 2 MHz                                                    | —   | –37.90 |     | —<br>dBm |
| In-band emissions          | F = F0 ± 3 MHz                                                    | —   | –41.30 |     | —<br>dBm |
|                            | F = F0 ± > 3 MHz                                                  | —   | –42.80 |     | —<br>dBm |
| Modulation characteristics | ∆ f2avg                                                           | —   | 220.00 |     | —<br>kHz |
|                            | ∆ f2max                                                           | —   | 205.00 |     | —<br>kHz |
| Carrier frequency offset   | —                                                                 | —   | –11.90 |     | —<br>kHz |

#### 7.2.2 Bluetooth LE RF Receiver (RX) Characteristics

Table 7-12. Bluetooth LE - Receiver Characteristics - 1 Mbps

<span id="page-28-2"></span><span id="page-28-0"></span>

|                                     | Table 7-12. Bluetooth LE - Receiver Characteristics - 1 Mbps |     |                      |     |                    |
|-------------------------------------|--------------------------------------------------------------|-----|----------------------|-----|--------------------|
|                                     |                                                              |     |                      |     |                    |
| Parameter                           | Description                                                  | Min | Typ                  | Max | Unit               |
| Sensitivity @30.8% PER              | —                                                            |     | —<br>–97             |     | —<br>dBm           |
| Maximum received signal @30.8% PER  | —                                                            |     | —                    | 10  | —<br>dBm           |
| Co-channel C/I                      | —                                                            |     | —                    | 7   | —<br>dB            |
|                                     | F = F0 + 1 MHz                                               |     | —<br>–4              |     | —<br>dB            |
|                                     | F = F0 – 1 MHz                                               |     | —<br>–4              |     | —<br>dB            |
| Adjacent channel selectivity C/I    | F = F0 + 2 MHz                                               |     | —<br>–29             |     | —<br>dB            |
|                                     | F = F0 – 2 MHz                                               |     | —<br>–31             |     | —<br>dB            |
|                                     | F ≥ F0 + 3 MHz                                               |     | —<br>–33<br>—<br>–35 |     | —<br>dB<br>—<br>dB |
|                                     | F ≤ F0 – 3 MHz<br>F ≥ F0 + 4 MHz                             |     | —<br>–35             |     | —<br>dB            |
|                                     | F ≤ F0 – 4 MHz                                               |     | —<br>–37             |     | —<br>dB            |
| Image frequency                     | —                                                            |     | —<br>–35             |     | —<br>dB            |
|                                     | F = Fimage<br>+ 1 MHz                                        |     | —<br>–40             |     | —<br>dB            |
| Adjacent channel to image frequency | F = Fimage<br>– 1 MHz                                        |     | —<br>–33             |     | —<br>dB            |
| Out-of-band blocking performance    | 30 MHz ~ 2000 MHz                                            |     | —<br>–6              |     | —<br>dBm           |
|                                     | 2003 MHz ~ 2399 MHz                                          |     | —<br>–26             |     | —<br>dBm           |
|                                     | 2484 MHz ~ 2997 MHz                                          |     | —<br>–25             |     | —<br>dBm           |
|                                     | 3000 MHz ~ 12.75 GHz                                         |     | —<br>–5              |     | —<br>dBm           |

Table 7-13. Bluetooth LE - Receiver Characteristics - 2 Mbps

|                                     | Table 7-13. Bluetooth LE - Receiver Characteristics - 2 Mbps |     |                      |     |                    |
|-------------------------------------|--------------------------------------------------------------|-----|----------------------|-----|--------------------|
|                                     |                                                              |     |                      |     |                    |
| Parameter                           | Description                                                  | Min | Typ                  | Max | Unit               |
| Sensitivity @30.8% PER              | —                                                            |     | —<br>–93             |     | —<br>dBm           |
| Maximum received signal @30.8% PER  | —                                                            |     | —                    | 5   | —<br>dBm           |
| Co-channel C/I                      | —                                                            |     | —                    | 10  | —<br>dB            |
|                                     | F = F0 + 2 MHz                                               |     | —<br>–8              |     | —<br>dB            |
|                                     | F = F0 – 2 MHz                                               |     | —<br>–7              |     | —<br>dB            |
| Adjacent channel selectivity C/I    | F = F0 + 4 MHz<br>F = F0 – 4 MHz                             |     | —<br>–32<br>—<br>–34 |     | —<br>dB<br>—<br>dB |
|                                     |                                                              |     | —<br>–39             |     | —<br>dB            |
|                                     | F ≥ F0 + 6 MHz<br>F ≤ F0 – 6 MHz                             |     | —<br>–39             |     | —<br>dB            |
| Image frequency                     | —                                                            |     | —<br>–32             |     | —<br>dB            |
|                                     | F = Fimage<br>+ 2 MHz                                        |     | —<br>–39             |     | —<br>dB            |
| Adjacent channel to image frequency | – 2 MHz(2)<br>F = Fimage                                     |     | —<br>–8              |     | —<br>dB            |
|                                     | 30 MHz ~ 2000 MHz                                            |     | —<br>–12             |     | —<br>dBm           |
|                                     | 2003 MHz ~ 2399 MHz                                          |     | —<br>–30             |     | —<br>dBm           |
| Out-of-band blocking performance    | 2484 MHz ~ 2997 MHz                                          |     | —<br>–28             |     | —<br>dBm           |

Table 7-14. Bluetooth LE - Receiver Characteristics - 125 Kbps

|                                                        | Table 7-14. Bluetooth LE - Receiver Characteristics - 125 Kbps |     |           |         |                     |
|--------------------------------------------------------|----------------------------------------------------------------|-----|-----------|---------|---------------------|
|                                                        |                                                                |     |           |         |                     |
| Parameter                                              | Description                                                    | Min | Typ       | Max     | Unit                |
| Sensitivity @30.8% PER                                 | —                                                              |     | —<br>–105 |         | —<br>dBm            |
| Maximum received signal @30.8% PER<br>Co-channel C/I   | —<br>—                                                         |     | —<br>—    | 10<br>2 | —<br>dBm<br>—<br>dB |
|                                                        | F = F0 + 1 MHz                                                 |     | —<br>–6   |         | —<br>dB             |
|                                                        | F = F0 – 1 MHz                                                 |     | —<br>–4   |         | —<br>dB             |
|                                                        | F = F0 + 2 MHz                                                 |     | —<br>–33  |         | —<br>dB             |
| Adjacent channel selectivity C/I                       | F = F0 – 2 MHz                                                 |     | —<br>–41  |         | —<br>dB             |
|                                                        | F ≥ F0 + 3 MHz                                                 |     | —<br>–37  |         | —<br>dB             |
|                                                        | F ≤ F0 – 3 MHz                                                 |     | —<br>–46  |         | —<br>dB             |
|                                                        | F ≥ F0 + 4 MHz                                                 |     | —<br>–40  |         | —<br>dB             |
|                                                        | F ≤ F0 – 4 MHz                                                 |     | —<br>–49  |         | —<br>dB             |
| Image frequency<br>Adjacent channel to image frequency | —                                                              |     | —<br>–40  |         | —<br>dB             |
|                                                        | F = Fimage<br>+ 1 MHz                                          |     | —<br>–46  |         | —<br>dB             |

Table 7-15. Bluetooth LE - Receiver Characteristics - 500 Kbps

| Parameter<br>Sensitivity @30.8% PER | Description<br>— | Min | Typ<br>—<br>–101 | Max | Unit<br>—<br>dBm |
|-------------------------------------|------------------|-----|------------------|-----|------------------|
|                                     |                  |     |                  |     |                  |

Cont'd on next page

Table 7-15 – cont'd from previous page

| 7<br>RF Characteristics          |                                        |     |                      |     |                    |
|----------------------------------|----------------------------------------|-----|----------------------|-----|--------------------|
|                                  |                                        |     |                      |     |                    |
|                                  | Table 7-15 – cont'd from previous page |     |                      |     |                    |
| Parameter                        | Description                            | Min | Typ                  | Max | Unit               |
| Co-channel C/I                   | —                                      |     | —                    | 3   | —<br>dB            |
|                                  | F = F0 + 1 MHz                         |     | —<br>–6              |     | —<br>dB            |
|                                  | F = F0 – 1 MHz                         |     | —                    | –7  | —<br>dB            |
| Adjacent channel selectivity C/I | F = F0 + 2 MHz                         |     | —<br>–34             |     | —<br>dB            |
|                                  | F = F0 – 2 MHz                         |     | —<br>–37             |     | —<br>dB            |
|                                  | F ≥ F0 + 3 MHz                         |     | —<br>–38             |     | —<br>dB            |
|                                  | F ≤ F0 – 3 MHz                         |     | —<br>–40<br>—<br>–40 |     | —<br>dB<br>—<br>dB |
|                                  | F ≥ F0 + 4 MHz<br>F ≤ F0 – 4 MHz       |     | —<br>–42             |     | —<br>dB            |
| Image frequency                  | —                                      |     | —<br>–40             |     | —<br>dB            |

# 8 Module Schematics

This is the reference design of the module.

<span id="page-31-1"></span><span id="page-31-0"></span>Figure 8-1. ESP32-C3-WROOM-02 Schematics

33

<span id="page-32-0"></span>Figure 8-2. ESP32-C3-WROOM-02U Schematics

# 9 Peripheral Schematics

<span id="page-33-0"></span>This is the typical application circuit of the module connected with peripheral components (for example, power supply, antenna, reset button, JTAG interface, and UART interface).

<span id="page-33-1"></span>Figure 9-1. Peripheral Schematics

- Soldering the EPAD to the ground of the base board is not a must, however, it can optimize thermal performance. If you choose to solder it, please apply the correct amount of soldering paste. Too much soldering paste may increase the gap between the module and the baseboard. As a result, the adhesion between other pins and the baseboard may be poor.
- To ensure that the power supply to the ESP32-C3 chip is stable during power-up, it is advised to add an RC delay circuit at the EN pin. The recommended setting for the RC delay circuit is usually R = 10 k $\Omega$  and C = 1  $\mu$ F. However, specific parameters should be adjusted based on the power-up timing of the module and the power-up and reset sequence timing of the chip. For ESP32-C3's power-up and reset sequence timing diagram, please refer Section 4.3 *Chip Power-up and Reset*.
- UARTO is used to download firmware and log output. When using the AT firmware, note that the UART GPIO is already configured. It is recommended to use the default configuration. Please refer to ESP-AT User Guide for ESP32-C3 > Section Hardware Connection.

# 10 Physical Dimensions

### <span id="page-34-1"></span>10.1 Module Dimensions

<span id="page-34-2"></span><span id="page-34-0"></span>Figure 10-1. ESP32-C3-WROOM-02 Physical Dimensions

<span id="page-34-3"></span>Figure 10-2. ESP32-C3-WROOM-02U Physical Dimensions

#### Note:

For information about tape, reel, and product marking, please refer to *ESP32-C3 Module Packaging Information*.

# 10.2 Dimensions of External Antenna Connector

<span id="page-35-0"></span>ESP32-C3-WROOM-02U uses the first generation external antenna connector as shown in Figure 10-3 *Dimensions of External Antenna Connector*. This connector is compatible with the following connectors:

- *•* U.FL Series connector from Hirose
- *•* [MHF I connector from I-PEX](#page-35-1)
- *•* AMC connector from Amphenol

<span id="page-35-1"></span>Figure 10-3. Dimensions of External Antenna Connector

The external antenna used for ESP32-C3-WROOM-02U during certification testing is

- *•* Certification except FCC: First generation monopole antenna, with material code TFPD05H08750011
- *•* FCC: Glue stick antenna, with material code TFPD05H09170011

The module does not include an external antenna upon shipment. If needed, select a suitable external antenna based on the product's usage environment and performance requirements.

It is recommended to select an antenna that meets the following requirements:

- *•* 2.4 GHz band
- *•* 50 Ω impedance
- *•* The maximum gain does not exceed the gain of the antenna used for certification, which is
  - Certification except FCC: 2.33 dBi
  - FCC: 1.57 dBi
- *•* The connector matches the specifications shown in Figure 10-3 *Dimensions of External Antenna Connector*

#### Note:

If you use an external antenna of a different type or gain, additional te[sting, such as EMC, may be required beyon](#page-35-1)d the exi[sting antenna](#page-35-1) test reports for Espressif modules. Specific requirements depend on the certification type.

# 11 PCB Layout Recommendations

#### <span id="page-37-0"></span>11.1 PCB Land Pattern

<span id="page-37-1"></span>This section provides the following resources for your reference:

- Figures for recommended PCB land patterns with all the dimensions needed for PCB design. See Figure 11-1 ESP32-C3-WROOM-02 Recommended PCB Land Pattern and Figure 11-2 ESP32-C3-WROOM-02U Recommended PCB Land Pattern.
- Source files of recommended PCB land patterns to measure dimensions not covered in Figure 11-1 and Figure 11-2. You can view the source files for <a href="ESP32-C3-WROOM-02">ESP32-C3-WROOM-02</a> and <a href="ESP32-C3-WROOM-02">ESP32-C3-WROOM-02</a> with Autodesk Viewer.
- 3D models of <u>ESP32-C3-WROOM-O2</u> and <u>ESP32-C3-WROOM-O2U</u>. Please make sure that you download the 3D model file in .STEP format. Beware that some browsers might add .txt.

<span id="page-37-2"></span>Figure 11-1. ESP32-C3-WROOM-O2 Recommended PCB Land Pattern

<span id="page-38-1"></span>Figure 11-2. ESP32-C3-WROOM-O2U Recommended PCB Land Pattern

# 11.2 Module Placement for PCB Design

<span id="page-38-0"></span>If module-on-board design is adopted, attention should be paid while positioning the module on the base board. The interference of the base board on the module's antenna performance should be minimized.

For details about module placement for PCB design, please refer to <u>ESP32-C3 Hardware Design Guidelines</u> > Section General Principles of PCB Layout for Modules.

# 12 Product Handling

# <span id="page-39-0"></span>12.1 Storage Conditions

<span id="page-39-1"></span>The products sealed in moisture barrier bags (MBB) should be stored in a non-condensing atmospheric environment of < 40 °C and 90%RH. The module is rated at the moisture sensitivity level (MSL) of 3.

After unpacking, the module must be soldered within 168 hours with the factory conditions 25±5 °C and 60%RH. If the above conditions are not met, the module needs to be baked.

# 12.2 Electrostatic Discharge (ESD)

<span id="page-39-2"></span>*•* Human body model (HBM): ±2000 V *•* Charged-device model (CDM): ±500 V

# 12.3 Reflow Profile

<span id="page-39-3"></span>Solder the module in a single reflow.

<span id="page-39-5"></span><span id="page-39-4"></span>Figure 12-1. Reflow Profile

# 12.4 Ultrasonic Vibration

<span id="page-40-0"></span>Avoid exposing Espressif modules to vibration from ultrasonic equipment, such as ultrasonic welders or ultrasonic cleaners. This vibration may induce resonance in the in-module crystal and lead to its malfunction or even failure. As a consequence, the module may stop working or its performance may deteriorate.

# Datasheet Versioning

| Datasheet Versioning            |                        |                           |                                                                                                                                                                                                                                                                         |
|---------------------------------|------------------------|---------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Datasheet<br>Version            | Status                 | Watermark                 | Definition                                                                                                                                                                                                                                                              |
| v0.1 ~ v0.5<br>(excluding v0.5) | Draft                  | Confidential              | This datasheet is under development for products<br>in the design stage. Specifications may change<br>without prior notice.<br>This datasheet is actively updated for products in                                                                                       |
| v0.5 ~ v1.0<br>(excluding v1.0) | Preliminary<br>release | Preliminary               | the verification stage. Specifications may change<br>before mass production, and the changes will be<br>documentation in the datasheet's Revision History.<br>This datasheet is publicly released for products in<br>mass production. Specifications are finalized, and |
| v1.0 and higher<br>Any version  | Official release<br>—  | —<br>Not<br>Recommended   | major changes will be communicated via Product<br>Change Notifications (PCN).<br>This datasheet is updated less frequently for                                                                                                                                          |
|                                 |                        | for New Design<br>(NRND)1 | products not recommended for new designs.                                                                                                                                                                                                                               |

<sup>1</sup> Watermark will be added to the datasheet title page only when all the product variants covered by this datasheet are not recommended for new designs.

<sup>2</sup> Watermark will be added to the datasheet title page only when all the product variants covered by this datasheet have reached end of life.

# Related Documentation and Resources

# <span id="page-42-0"></span>Related Documentation

- *•* ESP32-C3 Series Datasheet Specifications of the ESP32-C3 hardware.
- *•* ESP32-C3 Technical Reference Manual Detailed information on how to use the ESP32-C3 memory and peripherals.
- *•* [ESP32-C3](https://espressif.com/documentation/esp32-c3_datasheet_en.pdf) Hardware Design Guidelines Guidelines on how to integrate the ESP32-C3 into your hardware prod[uct.](https://espressif.com/documentation/esp32-c3_technical_reference_manual_en.pdf)
- *•* ESP32-C3 Series SoC Errata Descriptions of known errors in ESP32-C3 series of SoCs.
- *• [Certificates](https://espressif.com/documentation/esp32-c3_hardware_design_guidelines_en.pdf)*
  - https://espressif.com/en/support/documents/certificates
- *• [ESP32-C3 Product/Process](https://docs.espressif.com/projects/esp-chip-errata/en/latest/esp32c3/index.html) Change Notifications (PCN)* https://espressif.com/en/support/documents/pcns?keys=ESP32-C3
- *• ESP32-C3 Advisories* [Information on security, bugs, compa](https://espressif.com/en/support/documents/certificates?keys=&field_product_value%5B%5D=ESP32-C3-WROOM-02&field_product_value%5B%5D=ESP32-C3-WROOM-02U)tibility, component reliability.
  - https://espressif.com/en/support/documents/advisories?keys=ESP32-C3
- *• [Documentation Updates and Update Notification Subscription](https://espressif.com/en/support/documents/pcns?keys=ESP32-C3)* https://espressif.com/en/support/download/documents

### Dev[eloper Zone](https://espressif.com/en/support/documents/advisories?keys=ESP32-C3)

- *•* ESP-IDF [Programming](https://espressif.com/en/support/download/documents) Guide for ESP32-C3 Extensive documentation for the ESP-IDF development framework.
- *• ESP-IDF* and other development frameworks on GitHub. https://github.com/espressif
- *• ESP32 BBS Forum* [Engineer-to-Engineer \(E2](https://docs.espressif.com/projects/esp-idf/en/latest/esp32c3/get-started/index.html)E) Community for Espressif products where you can post questions, share knowledge, explore ideas, and help solve problems with fellow engineers. [https://esp32.com/](https://github.com/espressif)
- *• ESP-FAQ* A summary document of frequently asked questions released by Espressif. https://espressif.com/projects/esp-faq/en/latest/index.html
- *• [The ESP Journal](https://esp32.com/)* Best Practices, Articles, and Notes from Espressif folks. https://blog.espressif.com/
- *•* See the tabs *[SDKs and Demos](https://espressif.com/projects/esp-faq/en/latest/index.html)*, *Apps*, *Tools*, *AT Firmware*. https://espressif.com/en/support/download/sdks-demos

### Pro[ducts](https://blog.espressif.com/)

- *• ESP32-C3 Series SoCs* [Browse through all ESP32-C3 SoCs](https://espressif.com/en/support/download/sdks-demos).
  - https://espressif.com/en/products/socs?id=ESP32-C3
- *• ESP32-C3 Series Modules* Browse through all ESP32-C3-based modules.
  - https://espressif.com/en/products/modules?id=ESP32-C3
- *• ESP32-C3 Series DevKits* [Browse through all ESP32-C3-](https://espressif.com/en/products/socs?id=ESP32-C3)based devkits.
  - https://espressif.com/en/products/devkits?id=ESP32-C3
- *• ESP Product Selector* [Find an Espressif hardware product suita](https://espressif.com/en/products/modules?id=ESP32-C3)ble for your needs by comparing or applying filters. https://products.espressif.com/#/product-selector?language=en

# Contact Us

*•* See the tabs *Sales Questions*, *Technical Enquiries*, *Circuit Schematic & PCB Design Review*, *Get Samples* (Online stores), *Become Our Supplier*, *Comments & Suggestions*. https://espressif.com/en/contact-us/sales-questions

# Revision History

| Revision History<br>Date<br>2026-03-05 | Version<br>v1.7 | Release notes<br>• Table 1-1 ESP32-C3-WROOM-02 (ANT) Series Comparison1 and Table<br>1-2<br>ESP32-C3-WROOM-02U (CONN) Series Comparison: Updated "Ordering                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
|----------------------------------------|-----------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| 2025-07-14                             | v1.6            | Code" to "Part Number"; added ESP32-C3-WROOM-02-N8 and ESP32-<br>C3-WROOM-02U-N8 variants<br>• Added Section 4.3 Chip Power-up and Reset<br>• Added Section 6.5 Memory Specifications<br>• Section 9 Peripheral Schematics: Added a note about AT communication<br>using UART0<br>• Section 10.2 Dimensions of External Antenna Connector: Added the ex<br>ternal antenna information for certification                                                                                                                                                                                                                                                                                                                                                                                                                                        |
|                                        |                 | • Added Datasheet Versioning<br>According to updates in Compatibility Advisory for ESP32-C3 Chip Revision v1.1,                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| 2025-04-14<br>2024-09-19               | v1.5<br>v1.4    | updated SRAM space in note 6 for Table ESP32-C3-WROOM-02U (CONN) Se<br>ries Comparison<br>• Deleted the ESP32-C3-WROOM-02-N8 and ESP32-C3-WROOM-02U-N8<br>variants, updated notes about customizing modules with 8 MB or 16 MB<br>flash, and updated flash program/erase cycles, data retention time (note<br>4) and maximum clock frequency (note 7)in Table ESP32-C3-WROOM<br>02 (ANT) Series Comparison1 and Table<br>ESP32-C3-WROOM-02U (CONN)<br>Series Comparison<br>• Improved the wording and structure of following sections:<br>– Updated Section "Strapping Pins" and renamed to 4 Boot Configu<br>rations<br>– Added Chapter 5 Peripherals<br>– Updated Table "Wi-Fi RF Standards" and renamed to "Wi-Fi RF Char<br>acteristics"<br>– Added Section 11.2 Module Placement for PCB Design<br>– Optimized Figure 12-1 Reflow Profile |
| 2023-02-01                             | v1.3            | • Added<br>module<br>variants<br>ESP32-C3-WROOM-02-N8<br>and<br>ESP32-C3-<br>WROOM-02U-N8<br>• Updated the maximum value of "RF power control range" to 20 dBm in<br>Table Bluetooth LE RF Characteristics                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |

Cont'd on next page

#### Cont'd from previous page

| Revision History         |                 |                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
|--------------------------|-----------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
|                          |                 |                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| Date<br>2022-11-08       | Version<br>v1.2 | Cont'd from previous page<br>Release notes<br>• Changed Table Ordering Information to Table ESP32-C3-WROOM-02<br>(ANT) Series Comparison1 and Table<br>ESP32-C3-WROOM-02U (CONN)<br>Series Comparison<br>• Updated test condition descriptions and data in Section 6.4 Current Con<br>sumption Characteristics<br>• Updated "RF power control range" in Table Bluetooth LE RF Characteris                                                                                                                                                        |
|                          |                 | tics<br>• Added descriptions in Section 11.1 PCB Land Pattern                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| 2022-06-13<br>2021-08-20 | v1.1<br>v1.0    | Updated Table Ordering Information<br>• Updated module description on the title page<br>• Deleted Section "About This Document"<br>• Restructured Section 1.1 Features<br>• Updated Table 7-3 TX EVM Test1<br>• Updated Table 7-6 RX Adjacent Channel Rejection<br>• Updated Chapter 8 Module Schematics<br>• Updated ESP32-C3-WROOM-02U Module Dimensions<br>• Added descriptions in Section 10.2 Dimensions of External Antenna Con<br>nector<br>• Updated Section "Learning Resources" and renamed to Related Docu<br>mentation and Resources |
| 2021-05-17               | v0.7            | • Replaced "chip family" with "chip series" following Espressif's taxonomy<br>• Updated Section 4 Boot Configurations                                                                                                                                                                                                                                                                                                                                                                                                                            |
|                          |                 | • Updated ESP32-C3-WROOM-02U Module Dimensions                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| 2021-04-16               | v0.6            | Added information about ESP32-C3-WROOM-02U module                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |

#### Disclaimer and Copyright Notice

Information in this document, including URL references, is subject to change without notice.

ALL THIRD PARTY'S INFORMATION IN THIS DOCUMENT IS PROVIDED AS IS WITH NO WARRANTIES TO ITS AUTHENTICITY AND ACCURACY.

NO WARRANTY IS PROVIDED TO THIS DOCUMENT FOR ITS MERCHANTABILITY, NON-INFRINGEMENT, FITNESS FOR ANY PARTICULAR PURPOSE, NOR DOES ANY WARRANTY OTHERWISE ARISING OUT OF ANY PROPOSAL, SPECIFICATION OR SAMPLE.

All liability, including liability for infringement of any proprietary rights, relating to use of information in this document is disclaimed. No licenses express or implied, by estoppel or otherwise, to any intellectual property rights are granted herein.

The Wi-Fi Alliance Member logo is a trademark of the Wi-Fi Alliance. The Bluetooth logo is a registered trademark of Bluetooth SIG.

All trade names, trademarks and registered trademarks mentioned in this document are property of their respective owners, and are hereby acknowledged.

Copyright © 2026 Espressif Systems (Shanghai) Co., Ltd. All rights reserved.

www.espressif.com