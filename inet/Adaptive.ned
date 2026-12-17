// Independent, event-driven OMNeT++ replay. No INET switch is used here.
simple AdaptivePort
{
    parameters:
        @class(AdaptivePort);
}
network DynamicBench
{
    submodules:
        port: AdaptivePort;
}
