import inet.queueing.gate.PeriodicGate;
import inet.queueing.queue.PacketQueue;
import inet.queueing.source.PassivePacketSource;
import inet.queueing.scheduler.PriorityScheduler;
import inet.queueing.server.PacketServer;
import inet.queueing.sink.PassivePacketSink;

simple TraceSource
{
    parameters:
        string outputName;
        string inputName = default("arrivals.txt");
    gates:
        output out;
}
network Bench
{
    submodules:
        src: TraceSource;
        feedback: PacketQueue;
        video: PassivePacketSource { packetLength = 1520B; }
        ctrl: PeriodicGate { bitrate = 1Gbps; }
        bg: PeriodicGate { bitrate = 1Gbps; }
        arb: PriorityScheduler;
        link: PacketServer { processingTime = 0s; processingBitrate = 1Gbps; }
        sink: PassivePacketSink;
    connections:
        src.out --> feedback.in;
        feedback.out --> ctrl.in;
        video.out --> bg.in;
        ctrl.out --> arb.in++;
        bg.out --> arb.in++;
        arb.out --> link.in;
        link.out --> sink.in;
}
