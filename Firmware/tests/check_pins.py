"""Source-level pin cross-check against the released KiCad XML export."""
from pathlib import Path
from xml.etree import ElementTree as ET
import sys
n=ET.parse(sys.argv[1])
pads={(p.get('ref')+'.'+p.get('pin')):(net.get('name'),p.get('pinfunction'))
      for net in n.findall('nets/net') for p in net.findall('node')}
dts=Path('t20_b3/t20_b3_nrf54l15_cpuapp.dts').read_text()
pin=Path('t20_b3/t20_b3-pinctrl.dtsi').read_text()
for ref,num,net in [
    ('20','P2.01','PERMIT'),('6','P1.14','INT_N'),('7','P1.04','CELL_ADC'),
    ('8','P1.02','SDA'),('13','P1.03','SCL'),('14','P1.06','RX'),('15','P1.05','TX'),
    ('1','P1.09','MISO_RX'),('2','P1.10','MOSI_TX'),('3','P1.11','SCK_TX'),
    ('4','P1.12','NSS_TX'),('5','P1.13','BUSY'),('16','P1.07','IRQ'),('17','P1.08','RF_RST')]:
    assert pads['A1.'+ref]==(net,num+'_'+ref),ref
for net,refs in {'SDA':'U1.7','SCL':'U1.8','INT_N':'U1.9 TP3.1',
 'PERMIT':'R40.1','PG_N':'R40.2 R41.2 Q4.1 TP2.1 U1.3','CE_N':'R42.1 D4.1 Q4.3 TP1.1 U1.4',
 'RESET':'J2.1 A1.19','GND':'J2.2','SWDIO':'J2.3 A1.12','SWCLK':'J2.4 A1.11','V3V3':'J2.5 A2.25',
 'BUSY':'A2.7','IRQ':'A2.23','RF_RST':'A2.21','TX':'TP5.1','RX':'TP6.1'}.items():
    assert all(pads[ref][0]==net for ref in refs.split()),(net,refs)
for i in range(1,5):
    assert pads[f'A1.{i}'][0]==pads[f'RN1.{9-i}'][0]!=pads[f'RN1.{i}'][0]==pads[f'A2.{i+2}'][0]
for item in ['charge-permit-gpios = <&gpio2 1 GPIO_ACTIVE_HIGH>',
 'bq-alert-gpios = <&gpio1 14 (GPIO_PULL_UP | GPIO_ACTIVE_LOW)>',
 'nfct-pins-as-gpios','vbat-mv-multiplier = <10800>', 'NRF_SAADC_AIN0',
 'cs-gpios = <&gpio1 12 GPIO_ACTIVE_LOW>', 'reset-gpios = <&gpio1 8 GPIO_ACTIVE_LOW>',
 'busy-gpios = <&gpio1 13 GPIO_ACTIVE_HIGH>', 'irq-gpios = <&gpio1 7',
 'irq-dio = <8>', 'clock-frequency = <100000>','spi-max-frequency = <4000000>']:
    assert item in dts,item
for name,no in [('TWIM_SDA',2),('TWIM_SCL',3),('SPIM_SCK',11),('SPIM_MOSI',10),('SPIM_MISO',9),('UART_TX',5),('UART_RX',6)]:
    assert f'NRF_PSEL({name}, 1, {no})' in pin
print('PASS MT1-E schematic XML net names and DTS source, E73 pins, IRQ, I2C, PERMIT, RN1, E80, service pads, SWD.')
