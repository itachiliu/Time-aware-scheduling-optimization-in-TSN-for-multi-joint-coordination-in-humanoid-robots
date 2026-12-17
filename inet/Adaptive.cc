// Single-frame ATAS comparison, DOI 10.1007/s10922-022-09688-y.
// OMNeT++ event-level reference, independent of the Python gap batching.
// Arrivals are processed before dispatch at ties, then completions, then dispatch.
#include <omnetpp.h>
#include <cmath>
#include <algorithm>
#include <queue>
#include <fstream>
using namespace omnetpp;
class AdaptivePort : public cSimpleModule {
    using ns=long long;
    static constexpr ns ctrl=1184, vid=12160, never=1LL<<50;
    static constexpr ns begin=101000000, stop=1101000000;
    struct Stream { ns prev=-1, pred=never, lead=0; double mean=-1; };
    Stream streams[12];
    std::queue<int> pending;
    bool busy=false;
    std::ofstream result;
    cMessage *wake=nullptr;
    int nVideo=0;
    void arm(ns t) {
        if (wake->isScheduled()) cancelEvent(wake);
        if(t<stop) scheduleAt(SimTime(t,SIMTIME_NS),wake);
    }
    void initialize() override {
        result.open("Adaptive.txt");
        std::ifstream data("by_source.txt");
        if(!data || !result) throw cRuntimeError("missing replay files");
        wake=new cMessage("dispatch",30); wake->setSchedulingPriority(2);
        for(int k=0;k<1101;++k)
            for(int i=0;i<12;++i) {
                ns x; if(!(data>>x)) throw cRuntimeError("short input");
                auto m=new cMessage("arrive",i);m->setSchedulingPriority(-2);
                scheduleAt(SimTime(k*1000000LL+x,SIMTIME_NS),m);
            }
        arm(0);
    }
    void dispatch(ns t) {
        int id=-1; ns length=vid;
        if(!pending.empty()){
            id=pending.front();pending.pop();length=ctrl;
        } else {
            ns reopen=t, shut=never;
            for(const auto& s: streams) if(s.pred<never) {
                if(s.pred-s.lead>t) shut=std::min(shut,s.pred-s.lead);
                else reopen=std::max(reopen,s.pred+ctrl);
            }
            if(reopen>t){ arm(reopen); return; }
            if(t+vid>shut){ arm(shut); return; }
        }
        busy=true;
        auto m=new cMessage("finish",id+13);
        scheduleAt(SimTime(t+length,SIMTIME_NS),m);
    }
    void handleMessage(cMessage* msg) override {
        ns now=simTime().inUnit(SIMTIME_NS);
        if(msg==wake){dispatch(now);return;}
        int k=msg->getKind(); delete msg;
        if(k<12) {
            auto& s=streams[k];pending.push(k);
            if(s.prev>=0){
                if(s.pred!=never) s.lead=std::clamp(s.pred-now,s.lead,ctrl/2);
                ns sample=now-s.prev;
                s.mean=s.mean<0 ? sample : 0.3*sample+0.7*s.mean;
                s.pred=s.prev+static_cast<ns>(std::nearbyint(2*s.mean));
            }
            s.prev=now;
        } else {
            busy=false;
            if(now>=begin && now<stop) {
                if(k==12) nVideo++;
                else result<<now-begin<<" "<<k-13<<"\n";
            }
        }
        if(!busy) arm(now);
    }
    void finish() override {
        result<<"video "<<nVideo<<"\n"; result.close();
    }
  public:
    ~AdaptivePort() override {cancelAndDelete(wake);}
};
Define_Module(AdaptivePort);
