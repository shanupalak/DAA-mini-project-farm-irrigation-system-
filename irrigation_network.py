import matplotlib.pyplot as plt

# Simple Classes
class Field:
    def __init__(self, fid, crop, area, water_req):
        self.id = fid
        self.crop = crop
        self.need = area * water_req

class Source:
    def __init__(self, sid, capacity):
        self.id = sid
        self.capacity = capacity

class Network:
    def __init__(self):
        self.fields = {}
        self.sources = {}
        self.pipes = {}
    
    def add_field(self, f):
        self.fields[f.id] = f
    
    def add_source(self, s):
        self.sources[s.id] = s
    
    def add_pipe(self, src, fld, dist):
        self.pipes[(src, fld)] = dist
    
    def loss(self, distance):
        return min(distance * 0.0005, 0.3)

# Three Simple Algorithms
def algo_greedy(network):
    plan = {}
    for src_id, src in network.sources.items():
        remaining = src.capacity
        pipes = [(fid, d) for (s, fid), d in network.pipes.items() if s == src_id]
        pipes.sort(key=lambda x: x[1])
        
        for fld_id, dist in pipes:
            need = network.fields[fld_id].need
            loss_pct = network.loss(dist)
            total_need = need / (1 - loss_pct)
            
            if remaining >= total_need:
                plan[(src_id, fld_id)] = need
                remaining -= total_need
    return plan

def algo_priority(network):
    plan = {}
    priority = {'rice': 10, 'wheat': 9, 'vegetables': 8, 'corn': 7, 'sugarcane': 6, 'cotton': 5}
    fields_sorted = sorted(network.fields.values(), key=lambda f: -priority.get(f.crop, 5))
    
    sources_remaining = {s: network.sources[s].capacity for s in network.sources}
    
    for field in fields_sorted:
        for (src_id, fld_id), dist in network.pipes.items():
            if fld_id == field.id and sources_remaining[src_id] > 0:
                need = field.need
                loss_pct = network.loss(dist)
                total_need = need / (1 - loss_pct)
                
                if sources_remaining[src_id] >= total_need:
                    plan[(src_id, fld_id)] = need
                    sources_remaining[src_id] -= total_need
                    break
    return plan

def algo_efficient(network):
    plan = {}
    for src_id, src in network.sources.items():
        remaining = src.capacity
        pipes = [(fid, d) for (s, fid), d in network.pipes.items() if s == src_id]
        pipes.sort(key=lambda x: network.loss(x[1]))
        
        for fld_id, dist in pipes:
            need = network.fields[fld_id].need
            loss_pct = network.loss(dist)
            total_need = need / (1 - loss_pct)
            
            if remaining >= total_need:
                plan[(src_id, fld_id)] = need
                remaining -= total_need
    return plan

# Calculate Results
def calc_efficiency(network, plan):
    if not plan:
        return 0, 0, 0
    allocated = sum(plan.values())
    
    total_loss = 0
    for (src, fld), dist in network.pipes.items():
        if (src, fld) in plan:
            loss_pct = network.loss(dist)
            total_loss += plan[(src, fld)] * loss_pct
    
    total = allocated + total_loss
    efficiency = (allocated / total * 100) if total > 0 else 0
    return efficiency, allocated, total_loss

# Print Results
def print_results(network, results):
    print("\n" + "="*50)
    print("AQUAFLOW OPTIMIZER - IRRIGATION SYSTEM")
    print("="*50)
    
    print("\nWater Sources:")
    for s in network.sources.values():
        print(f"  {s.id}: {s.capacity}L")
    
    print("\nFields:")
    total_need = 0
    for f in network.fields.values():
        print(f"  {f.id} ({f.crop}): {f.need:.0f}L/day")
        total_need += f.need
    
    total_avail = sum(s.capacity for s in network.sources.values())
    print(f"\nTotal Requirement: {total_need:.0f}L")
    print(f"Total Available: {total_avail:.0f}L")
    
    print("\n" + "="*50)
    print("ALGORITHM RESULTS")
    print("="*50)
    
    for algo, result in results.items():
        print(f"\n{algo}:")
        print(f"  Efficiency: {result['eff']:.2f}%")
        print(f"  Allocated: {result['alloc']:.0f}L")
        print(f"  Loss: {result['loss']:.0f}L")
    
    best = max(results.items(), key=lambda x: x[1]['eff'])
    print(f"\n✓ BEST: {best[0]} ({best[1]['eff']:.2f}%)")

# Visualize
def visualize(network, results):
    fig, axes = plt.subplots(2, 3, figsize=(14, 8))
    
    algos = list(results.keys())
    colors = ['#3498db', '#2ecc71', '#e74c3c']
    
    # Chart 1: Efficiency
    ax = axes[0, 0]
    effs = [results[a]['eff'] for a in algos]
    bars = ax.bar(algos, effs, color=colors, edgecolor='black', linewidth=1.5)
    for bar in bars:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2, h, f'{h:.1f}%', ha='center', va='bottom', fontweight='bold')
    ax.set_ylabel('Efficiency (%)', fontweight='bold')
    ax.set_title('Algorithm Efficiency', fontweight='bold')
    ax.set_ylim(0, 100)
    ax.tick_params(axis='x', rotation=15)
    
    # Chart 2: Water Allocated
    ax = axes[0, 1]
    allocs = [results[a]['alloc'] for a in algos]
    bars = ax.bar(algos, allocs, color=colors, edgecolor='black', linewidth=1.5)
    for bar in bars:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2, h, f'{h:.0f}L', ha='center', va='bottom', fontweight='bold', fontsize=8)
    ax.set_ylabel('Water (L)', fontweight='bold')
    ax.set_title('Water Allocated', fontweight='bold')
    ax.tick_params(axis='x', rotation=15)
    
    # Chart 3: Water Loss
    ax = axes[0, 2]
    losses = [results[a]['loss'] for a in algos]
    bars = ax.bar(algos, losses, color=colors, edgecolor='black', linewidth=1.5)
    for bar in bars:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2, h, f'{h:.0f}L', ha='center', va='bottom', fontweight='bold', fontsize=8)
    ax.set_ylabel('Loss (L)', fontweight='bold')
    ax.set_title('Water Loss', fontweight='bold')
    ax.tick_params(axis='x', rotation=15)
    
    # Chart 4: Stacked Bar
    ax = axes[1, 0]
    ax.bar(range(len(algos)), allocs, label='Allocated', color='#2ecc71', edgecolor='black', linewidth=1.5)
    ax.bar(range(len(algos)), losses, bottom=allocs, label='Loss', color='#e74c3c', edgecolor='black', linewidth=1.5)
    ax.set_xticks(range(len(algos)))
    ax.set_xticklabels(algos, rotation=15)
    ax.set_ylabel('Water (L)', fontweight='bold')
    ax.set_title('Allocation vs Loss', fontweight='bold')
    ax.legend()
    
    # Chart 5: Water Balance
    ax = axes[1, 1]
    req = sum(f.need for f in network.fields.values())
    avail = sum(s.capacity for s in network.sources.values())
    ax.bar(['Requirement', 'Available'], [req, avail], color=['#e67e22', '#27ae60'], edgecolor='black', linewidth=1.5, width=0.5)
    ax.text(0, req, f'{req:.0f}L', ha='center', va='bottom', fontweight='bold')
    ax.text(1, avail, f'{avail:.0f}L', ha='center', va='bottom', fontweight='bold')
    ax.set_ylabel('Water (L)', fontweight='bold')
    ax.set_title('Water Balance', fontweight='bold')
    
    # Chart 6: Field Requirements
    ax = axes[1, 2]
    flds = list(network.fields.keys())
    needs = [network.fields[f].need for f in flds]
    crop_colors = {'rice': '#3498db', 'wheat': '#f39c12', 'vegetables': '#27ae60', 'corn': '#e74c3c', 'sugarcane': '#9b59b6', 'cotton': '#16a085'}
    cols = [crop_colors.get(network.fields[f].crop, '#95a5a6') for f in flds]
    bars = ax.barh(flds, needs, color=cols, edgecolor='black', linewidth=1.5)
    for bar in bars:
        w = bar.get_width()
        ax.text(w, bar.get_y() + bar.get_height()/2, f'{w:.0f}L', ha='left', va='center', fontweight='bold', fontsize=8)
    ax.set_xlabel('Need (L)', fontweight='bold')
    ax.set_title('Field Requirements', fontweight='bold')
    
    plt.suptitle('AquaFlow Optimizer - Analysis', fontsize=13, fontweight='bold')
    plt.tight_layout()
    plt.show()

# Main
def main():
    network = Network()
    
    # New Data Set
    network.add_source(Source('Reservoir-1', 70000))
    network.add_source(Source('Pump-Station-A', 40000))
    network.add_source(Source('Rain-Harvest', 20000))
    
    network.add_field(Field('F1', 'sugarcane', 6, 7500))
    network.add_field(Field('F2', 'rice', 4, 8500))
    network.add_field(Field('F3', 'cotton', 3, 6000))
    network.add_field(Field('F4', 'wheat', 5, 5000))
    network.add_field(Field('F5', 'vegetables', 2, 7000))
    
    # Updated Pipes (distances)
    network.add_pipe('Reservoir-1', 'F1', 120)
    network.add_pipe('Reservoir-1', 'F2', 150)
    network.add_pipe('Reservoir-1', 'F3', 300)
    network.add_pipe('Pump-Station-A', 'F3', 90)
    network.add_pipe('Pump-Station-A', 'F4', 100)
    network.add_pipe('Pump-Station-A', 'F5', 180)
    network.add_pipe('Rain-Harvest', 'F2', 80)
    network.add_pipe('Rain-Harvest', 'F5', 60)
    
    # Run Algorithms
    p1 = algo_greedy(network)
    e1, a1, l1 = calc_efficiency(network, p1)
    
    p2 = algo_priority(network)
    e2, a2, l2 = calc_efficiency(network, p2)
    
    p3 = algo_efficient(network)
    e3, a3, l3 = calc_efficiency(network, p3)
    
    results = {
        'Greedy': {'eff': e1, 'alloc': a1, 'loss': l1},
        'Priority': {'eff': e2, 'alloc': a2, 'loss': l2},
        'Efficient': {'eff': e3, 'alloc': a3, 'loss': l3}
    }
    
    print_results(network, results)
    visualize(network, results)

if __name__ == "__main__":
    main()
