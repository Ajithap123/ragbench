# Kubernetes Networking & Service Discovery

## Pod-to-Pod Flat Network Model
Kubernetes mandates that every Pod receives its own cluster-routable IP address and can communicate with any other Pod without Network Address Translation (NAT). Container Network Interface (CNI) plugins such as Cilium (eBPF-based), Calico (BGP routing), or Flannel (VXLAN overlay) implement this flat address space across nodes.

## Services, kube-proxy, and eBPF
Because Pods are ephemeral and change IP addresses on reschedule, Kubernetes Services provide a stable virtual IP (ClusterIP) and DNS record via CoreDNS. Historically, kube-proxy programmed iptables rules on every node to load-balance ClusterIP traffic across healthy EndpointSlices. At large scale (thousands of services), linear iptables traversal adds latency; IPVS hash tables or Cilium eBPF socket-level load balancing reduce this overhead to O(1).

## Ingress and Gateway API
External HTTP/HTTPS traffic enters the cluster through an Ingress controller or the newer Gateway API. The Gateway API separates infrastructure provisioning (GatewayClass, Gateway) from application routing rules (HTTPRoute), enabling native traffic splitting for canary rollouts, header-based routing, and TLS termination.
