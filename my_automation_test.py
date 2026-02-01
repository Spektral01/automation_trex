# get TRex APIs
from trex_stl_lib.api import *
import sys
sys.path.append('/home/hw5000/.local/lib/python3.9/site-packages')
import numpy as np
 
c = STLClient(server = '127.0.0.1')
c.connect()
 
try:
    # create a base packet with scapy
    base_pkt_dir_a = Ether()/IP(src="10.0.1.1", dst="10.0.0.1")/UDP(dport=5001,sport=50001)
    base_pkt_dir_b = Ether()/IP(src="10.0.0.1", dst="10.0.1.1")/UDP(dport=50001,sport=5001)
 
    # pps : float
    # Packets per second
    #
    # bps_L1 : float
    # Bits per second L1 (with IPG)
    #
    # bps_L2 : float
    # Bits per second L2 (Ethernet-FCS)
    print(sys.argv[1])
    packet_size = int(float(sys.argv[1])) - 4
    iPps = int(sys.argv[2])
    def pad(base_pkt):
        pad = (packet_size - len(base_pkt)) * 'x'
        return pad
 
    s1 = STLStream(packet = STLPktBuilder(pkt = base_pkt_dir_a/pad(base_pkt_dir_a)), mode=STLTXCont(pps=iPps), flow_stats=STLFlowLatencyStats(pg_id=1))
    s2 = STLStream(packet = STLPktBuilder(pkt = base_pkt_dir_b/pad(base_pkt_dir_b)), mode=STLTXCont(pps=iPps), flow_stats=STLFlowLatencyStats(pg_id=2))

 
    my_ports = [0, 1]
 
    c.reset(ports = [my_ports[0], my_ports[1]])
 
    # add the streams
    c.add_streams(s1, ports = my_ports[0])
    c.add_streams(s2, ports = my_ports[1])

 
    # start traffic with limit of 10 seconds (otherwise it will continue forever)
    # bi direction
    testduration = int(sys.argv[3])
    c.start(ports=[my_ports[0], my_ports[1]], duration=testduration)
    # hold until traffic ends
    c.wait_on_traffic()
 
    # check out the stats
    stats = c.get_stats()
 
    # get global stats
    totalstats = stats['global']
    totaltx = round(stats['flow_stats'][1]['tx_bytes']['total']) + round(stats['flow_stats'][2]['tx_bytes']['total'])
    totalrx = round(stats['flow_stats'][1]['rx_bytes']['total']) + round(stats['flow_stats'][2]['rx_bytes']['total'])
    opackets = stats[0]['opackets'] + stats[1]['opackets']
    ipackets = stats[1]['ipackets'] + stats[0]['ipackets']
    opackets0 = stats[0]['opackets']
    ipackets0 = stats[0]['ipackets']
    opackets1 = stats[1]['opackets']
    ipackets1 = stats[1]['ipackets']

    print('Transmit: {}Byte Receive: {}Byte'.format((totaltx), (totalrx)))
    c.clear_stats(ports = [my_ports[0], my_ports[1]])
 
    # get flow stats
    totalstats = stats['flow_stats']

    pgids = c.get_active_pgids()
    for i in range(1,8):
        time.sleep(1)
        stats = c.get_pgid_stats(pgids['latency'])
        flow_stats = stats['flow_stats'].get(5)
    stats = c.get_pgid_stats(pgids['latency'])
    flow_stats = stats['flow_stats'].get(5)
    global_lat_stats = stats['latency']
    lat0 = global_lat_stats[1]['latency']
    jit0 = lat0['jitter']
    avg0 = lat0['average']
    last_max0 = lat0['last_max']
    total_max0 = lat0['total_max']
    total_min0 = lat0['total_min']
    orig_stdout = sys.stdout
    f = open('res_log.txt', 'a')
    sys.stdout = f
    print()
    print('~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~')
    print('Result for', packet_size+4, 'packet size and', iPps, 'pps:', file=f)
    print('Transmit: {}Byte Receive: {}Byte'.format((totaltx), (totalrx)))
    print('Port 0 TX: {} MBit/s',(totaltx / testduration * 8 / 1000000 / 2), file=f)
    print('Port 0 OPacket: {}', opackets, file=f)
    print('Port 1 RX: {} MBit/s', (totalrx / testduration * 8 / 1000000 / 2), file=f)
    print('Port 1 IPacket: {}', ipackets, file=f)
    print('Average latency(usec): ', avg0, file=f)
    print('Jitter: ', jit0, file=f)
    print('Maximum latency measured between last two data reads from server: ', last_max0, file=f)
    print('Maximum latency measured over the stream lifetime (usec): ', total_max0, file=f)
    print('Minimum latency measured over the stream lifetime (usec): ', total_min0, file=f) 
    print('Port 0 loss: ', (opackets0 - ipackets0)*100/opackets0, file=f)
    print('Port 1 loss: ', (opackets1 - ipackets1)*100/opackets1, file=f)
    print(((opackets - ipackets)*100)/opackets)
    sys.stdout = orig_stdout
    f.close()
#print(stats)

except STLError as e:
    print(e)
 
finally:
    c.disconnect()
