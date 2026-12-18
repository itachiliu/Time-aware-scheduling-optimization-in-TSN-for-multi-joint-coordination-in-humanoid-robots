#include <omnetpp.h>
#include "inet/common/packet/Packet.h"
#include "inet/common/packet/chunk/ByteCountChunk.h"
#include <fstream>
using namespace omnetpp;
class TraceSource : public cSimpleModule, public cListener {
    std::ofstream log_;
    std::ifstream data;
    int cycle=0, video=0;
    void initialize() override {
        data.open(par("inputName").stringValue());
        log_.open(par("outputName").stringValue());
        if (!data || !log_) throw cRuntimeError("Cannot open input or output");
        getParentModule()->getSubmodule("link")->subscribe("packetPushed",this);
        scheduleAt(SIMTIME_ZERO,new cMessage("load"));
    }
    void handleMessage(cMessage *msg) override {
        int a=0;
        for(int i=0;i<12;i++){
            if(!(data>>a)){
                if(i) throw cRuntimeError("Incomplete cycle");
                delete msg;
                return;
            }
            auto p=new inet::Packet("joint",inet::makeShared<inet::ByteCountChunk>(inet::B(148)));
            p->setKind(i);
            sendDelayed(p,SimTime(a,SIMTIME_NS),"out");
        }
        ++cycle;
        scheduleAt(simTime()+SimTime(1,SIMTIME_MS),msg);
    }
    void receiveSignal(cComponent *,simsignal_t,cObject *o,cObject *) override {
        auto p=check_and_cast<inet::Packet *>(o);
        auto ns=simTime().inUnit(SIMTIME_NS);
        if(p->getByteLength()==148) log_<<ns<<" "<<p->getKind()<<"\n";
        else if(ns>=1000000) video++;
    }
    void finish() override {
        log_<<"video "<<video<<"\n";
        log_.close();
        getParentModule()->getSubmodule("link")->unsubscribe("packetPushed",this);
    }
};
Define_Module(TraceSource);
