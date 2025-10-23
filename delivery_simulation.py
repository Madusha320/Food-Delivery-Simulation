import random
import heapq
import statistics
from collections import defaultdict

class Event:
    """Represents an event in the discrete-event simulation"""
    def __init__(self, time, event_type, data=None):
        self.time = time
        self.type = event_type
        self.data = data
    
    def __lt__(self, other):
        return self.time < other.time

class DeliverySimulation:
    """Self-contained food delivery dispatch system simulation"""
    
    def __init__(self, num_drivers=5, order_interarrival_mean=5, 
                 drive_time_mean=25, drive_time_std=5, sim_time=720):
        # Simulation parameters
        self.num_drivers = num_drivers
        self.order_interarrival_mean = order_interarrival_mean
        self.drive_time_mean = drive_time_mean
        self.drive_time_std = drive_time_std
        self.sim_time = sim_time
        
        # Simulation state
        self.current_time = 0
        self.event_queue = []
        self.available_drivers = list(range(num_drivers))
        self.busy_drivers = {}  # driver_id: completion_time
        self.order_queue = []
        self.completed_orders = []
        
        # Metrics tracking
        self.metrics = {
            'wait_times': [],
            'driver_idle_times': [],
            'driver_busy_time': [0] * num_drivers,
            'orders_processed': 0,
            'max_queue_length': 0
        }
        
        # Driver availability tracking
        self.driver_last_available = [0] * num_drivers
        
    def schedule_event(self, event):
        """Add an event to the priority queue"""
        heapq.heappush(self.event_queue, event)
    
    def run(self):
        """Run the complete simulation"""
        # Schedule initial order arrival
        first_order_time = random.expovariate(1.0 / self.order_interarrival_mean)
        self.schedule_event(Event(first_order_time, 'ORDER_ARRIVAL'))
        
        # Main simulation loop
        while self.event_queue and self.current_time <= self.sim_time:
            event = heapq.heappop(self.event_queue)
            self.current_time = event.time
            
            if event.type == 'ORDER_ARRIVAL':
                self.handle_order_arrival(event)
            elif event.type == 'DRIVER_FREE':
                self.handle_driver_free(event)
            elif event.type == 'ASSIGN_ORDER':
                self.handle_assign_order(event)
        
        # Calculate final metrics
        self.calculate_final_metrics()
    
    def handle_order_arrival(self, event):
        """Process a new order arrival"""
        order_id = len(self.completed_orders) + len(self.order_queue) + 1
        order = {
            'id': order_id,
            'arrival_time': self.current_time,
            'assigned_time': None,
            'driver_id': None
        }
        
        self.order_queue.append(order)
        
        # Schedule next order arrival
        next_order_time = self.current_time + random.expovariate(1.0 / self.order_interarrival_mean)
        if next_order_time <= self.sim_time:
            self.schedule_event(Event(next_order_time, 'ORDER_ARRIVAL'))
        
        # Try to assign order immediately if drivers are available
        if self.available_drivers:
            self.schedule_event(Event(self.current_time, 'ASSIGN_ORDER'))
        
        # Update max queue length metric
        self.metrics['max_queue_length'] = max(self.metrics['max_queue_length'], len(self.order_queue))
    
    def handle_driver_free(self, event):
        """Process a driver becoming available"""
        driver_id = event.data['driver_id']
        self.available_drivers.append(driver_id)
        self.driver_last_available[driver_id] = self.current_time
        
        # Try to assign waiting orders
        if self.order_queue:
            self.schedule_event(Event(self.current_time, 'ASSIGN_ORDER'))
    
    def handle_assign_order(self, event):
        """Assign order to available driver"""
        if self.available_drivers and self.order_queue:
            driver_id = self.available_drivers.pop(0)
            order = self.order_queue.pop(0)
            
            # Calculate driver idle time
            idle_time = self.current_time - self.driver_last_available[driver_id]
            self.metrics['driver_idle_times'].append(idle_time)
            
            # Update order information
            order['assigned_time'] = self.current_time
            order['driver_id'] = driver_id
            wait_time = self.current_time - order['arrival_time']
            self.metrics['wait_times'].append(wait_time)
            
            # Generate drive time and schedule driver completion
            drive_time = max(1, random.gauss(self.drive_time_mean, self.drive_time_std))
            completion_time = self.current_time + drive_time
            
            # Update driver busy time
            self.metrics['driver_busy_time'][driver_id] += drive_time
            
            self.schedule_event(Event(completion_time, 'DRIVER_FREE', {'driver_id': driver_id}))
            self.completed_orders.append(order)
            self.metrics['orders_processed'] += 1
    
    def calculate_final_metrics(self):
        """Calculate final performance metrics"""
        metrics = self.metrics
        
        if metrics['wait_times']:
            metrics['avg_wait_time'] = statistics.mean(metrics['wait_times'])
            metrics['max_wait_time'] = max(metrics['wait_times'])
        else:
            metrics['avg_wait_time'] = 0
            metrics['max_wait_time'] = 0
            
        if metrics['driver_idle_times']:
            metrics['avg_idle_time'] = statistics.mean(metrics['driver_idle_times'])
        else:
            metrics['avg_idle_time'] = 0
            
        # Calculate utilization
        total_possible_time = self.num_drivers * min(self.current_time, self.sim_time)
        if total_possible_time > 0:
            total_busy_time = sum(metrics['driver_busy_time'])
            metrics['utilization'] = total_busy_time / total_possible_time
        else:
            metrics['utilization'] = 0
    
    def print_results(self):
        """Print simulation results"""
        print("\n" + "="*50)
        print("SIMULATION RESULTS")
        print("="*50)
        print(f"Simulation Time: {self.sim_time} minutes")
        print(f"Number of Drivers: {self.num_drivers}")
        print(f"Order Interarrival Mean: {self.order_interarrival_mean} minutes")
        print(f"Drive Time Mean: {self.drive_time_mean} minutes")
        print("\n--- PERFORMANCE METRICS ---")
        print(f"Orders Processed: {self.metrics['orders_processed']}")
        print(f"Average Customer Wait Time: {self.metrics['avg_wait_time']:.2f} minutes")
        print(f"Maximum Customer Wait Time: {self.metrics['max_wait_time']:.2f} minutes")
        print(f"Average Driver Idle Time: {self.metrics['avg_idle_time']:.2f} minutes")
        print(f"Driver Utilization: {self.metrics['utilization']:.2%}")
        print(f"Maximum Queue Length: {self.metrics['max_queue_length']}")
        print("="*50)

def run_scenarios():
    """Run and compare different scenarios"""
    scenarios = {
        'Scenario 1 (Baseline)': {
            'num_drivers': 5,
            'order_interarrival_mean': 5,
            'drive_time_mean': 25
        },
        'Scenario 2 (High Demand)': {
            'num_drivers': 5,
            'order_interarrival_mean': 3,
            'drive_time_mean': 25
        },
        'Scenario 3 (More Drivers)': {
            'num_drivers': 8,
            'order_interarrival_mean': 3,
            'drive_time_mean': 25
        }
    }
    
    results = {}
    
    for scenario_name, params in scenarios.items():
        print(f"\nRunning {scenario_name}...")
        sim = DeliverySimulation(**params)
        sim.run()
        sim.print_results()
        results[scenario_name] = sim.metrics.copy()
    
    return results

def create_simple_visualization(results):
    """Create simple text-based visualization of results"""
    print("\n" + "="*60)
    print("COMPARATIVE ANALYSIS OF SCENARIOS")
    print("="*60)
    
    # Header
    print(f"{'Scenario':<25} {'Avg Wait Time':<15} {'Avg Idle Time':<15} {'Utilization':<12} {'Throughput':<10}")
    print("-"*60)
    
    for scenario, metrics in results.items():
        print(f"{scenario:<25} {metrics['avg_wait_time']:<15.2f} {metrics['avg_idle_time']:<15.2f} "
              f"{metrics['utilization']:<11.1%} {metrics['orders_processed']:<10}")

if __name__ == "__main__":
    print("Food Delivery Dispatch System Simulation")
    print("No external libraries required - using only Python standard library")
    
    # Run all scenarios
    results = run_scenarios()
    
    # Create comparative visualization
    create_simple_visualization(results)
    
    # Run a single demo simulation with more detailed output
    print("\n" + "="*60)
    print("DETAILED DEMO SIMULATION")
    print("="*60)
    
    demo_sim = DeliverySimulation(num_drivers=3, order_interarrival_mean=4, sim_time=240)
    demo_sim.run()
    demo_sim.print_results()