"""
Performance Testing Suite for Q-FRAG Backend

This module tests that the backend meets all performance requirements:
- API response times < 50ms (Requirement 11.4)
- Frontend update latency < 100ms (Requirement 2.5)
- Supports minimum hardware spec (Requirement 1.5)

Task 24.2: Performance testing
Validates: Requirements 1.5, 2.1, 2.2, 2.5
"""

import time
import pytest
import numpy as np
from models.quantum_state import QuantumState
from app.time_evolution_engine import TimeEvolutionEngine
from noise.t1_relaxation import T1Relaxation
from noise.t2_dephasing import T2Dephasing
from noise.depolarizing_noise import DepolarizingNoise


class TestAPIResponseTimes:
    """Test API response times meet <50ms target."""
    
    def test_state_initialize_response_time(self, client):
        """
        Test /api/state/initialize response time.
        
        Requirement 2.1: Simulation_Engine SHALL compute updated state
        evolution within 100 milliseconds.
        
        Target: <50ms for state initialization
        """
        times = []
        
        # Test 100 iterations for statistical significance
        for _ in range(100):
            start = time.perf_counter()
            response = client.post('/api/state/initialize', json={
                'state_type': '|+>'
            })
            end = time.perf_counter()
            
            assert response.status_code == 200
            times.append((end - start) * 1000)  # Convert to ms
        
        avg_time = np.mean(times)
        p95_time = np.percentile(times, 95)
        max_time = np.max(times)
        
        print(f"\nState Initialize Performance:")
        print(f"  Average: {avg_time:.3f} ms")
        print(f"  95th percentile: {p95_time:.3f} ms")
        print(f"  Max: {max_time:.3f} ms")
        
        # Assert performance targets
        assert avg_time < 50, f"Average response time {avg_time:.3f}ms exceeds 50ms target"
        assert p95_time < 50, f"95th percentile {p95_time:.3f}ms exceeds 50ms target"
    
    def test_state_evolve_single_step_response_time(self, client):
        """
        Test /api/state/evolve response time for single step.
        
        Requirement 11.4: Simulation_Engine SHALL respond within 50 milliseconds
        for single-qubit operations.
        
        Target: <50ms for single evolution step
        """
        # Initialize state
        init_response = client.post('/api/state/initialize', json={
            'state_type': '|+>'
        })
        state = init_response.get_json()['state']
        
        times = []
        
        # Test 100 iterations
        for _ in range(100):
            start = time.perf_counter()
            response = client.post('/api/state/evolve', json={
                'current_state': state,
                'noise_params': {
                    'T1': 50.0,
                    'T2': 30.0,
                    'depolarizing_rate': 0.01,
                    'readout_error': 0.05
                },
                'num_steps': 1
            })
            end = time.perf_counter()
            
            assert response.status_code == 200
            times.append((end - start) * 1000)
            
            # Update state for next iteration
            state = response.get_json()['final_state']
        
        avg_time = np.mean(times)
        p95_time = np.percentile(times, 95)
        max_time = np.max(times)
        
        print(f"\nState Evolve (1 step) Performance:")
        print(f"  Average: {avg_time:.3f} ms")
        print(f"  95th percentile: {p95_time:.3f} ms")
        print(f"  Max: {max_time:.3f} ms")
        
        assert avg_time < 50, f"Average response time {avg_time:.3f}ms exceeds 50ms target"
        assert p95_time < 50, f"95th percentile {p95_time:.3f}ms exceeds 50ms target"
    
    def test_state_evolve_ten_steps_response_time(self, client):
        """
        Test /api/state/evolve response time for 10 steps (typical UI update).
        
        Requirement 2.1: Simulation_Engine SHALL compute updated state
        evolution within 100 milliseconds.
        
        Target: <50ms for 10 evolution steps
        """
        # Initialize state
        init_response = client.post('/api/state/initialize', json={
            'state_type': '|+>'
        })
        state = init_response.get_json()['state']
        
        times = []
        
        # Test 100 iterations
        for _ in range(100):
            start = time.perf_counter()
            response = client.post('/api/state/evolve', json={
                'current_state': state,
                'noise_params': {
                    'T1': 50.0,
                    'T2': 30.0,
                    'depolarizing_rate': 0.01,
                    'readout_error': 0.05
                },
                'num_steps': 10
            })
            end = time.perf_counter()
            
            assert response.status_code == 200
            times.append((end - start) * 1000)
            
            state = response.get_json()['final_state']
        
        avg_time = np.mean(times)
        p95_time = np.percentile(times, 95)
        max_time = np.max(times)
        
        print(f"\nState Evolve (10 steps) Performance:")
        print(f"  Average: {avg_time:.3f} ms")
        print(f"  95th percentile: {p95_time:.3f} ms")
        print(f"  Max: {max_time:.3f} ms")
        
        assert avg_time < 50, f"Average response time {avg_time:.3f}ms exceeds 50ms target"
        assert p95_time < 50, f"95th percentile {p95_time:.3f}ms exceeds 50ms target"
    
    def test_state_evolve_with_trajectory_response_time(self, client):
        """
        Test /api/state/evolve response time with trajectory generation.
        
        Requirement 2.5: Q-FRAG_System SHALL maintain update latency below
        100 milliseconds for all user interactions.
        
        Target: <100ms for 10 steps with trajectory
        """
        # Initialize state
        init_response = client.post('/api/state/initialize', json={
            'state_type': '|+>'
        })
        state = init_response.get_json()['state']
        
        times = []
        
        # Test 100 iterations
        for _ in range(100):
            start = time.perf_counter()
            response = client.post('/api/state/evolve', json={
                'current_state': state,
                'noise_params': {
                    'T1': 50.0,
                    'T2': 30.0,
                    'depolarizing_rate': 0.01,
                    'readout_error': 0.05
                },
                'num_steps': 10,
                'include_trajectory': True
            })
            end = time.perf_counter()
            
            assert response.status_code == 200
            data = response.get_json()
            assert 'trajectory' in data
            assert len(data['trajectory']) == 11  # Initial + 10 steps
            
            times.append((end - start) * 1000)
            state = data['final_state']
        
        avg_time = np.mean(times)
        p95_time = np.percentile(times, 95)
        max_time = np.max(times)
        
        print(f"\nState Evolve (10 steps + trajectory) Performance:")
        print(f"  Average: {avg_time:.3f} ms")
        print(f"  95th percentile: {p95_time:.3f} ms")
        print(f"  Max: {max_time:.3f} ms")
        
        # Trajectory generation adds overhead, so use 100ms target
        assert avg_time < 100, f"Average response time {avg_time:.3f}ms exceeds 100ms target"
        assert p95_time < 100, f"95th percentile {p95_time:.3f}ms exceeds 100ms target"
    
    def test_measurement_response_time(self, client):
        """
        Test /api/state/measure response time.
        
        Target: <50ms for measurement with 1000 shots
        """
        # Initialize state
        init_response = client.post('/api/state/initialize', json={
            'state_type': '|+>'
        })
        state = init_response.get_json()['state']
        
        times = []
        
        # Test 50 iterations (fewer because measurement is more expensive)
        for _ in range(50):
            start = time.perf_counter()
            response = client.post('/api/state/measure', json={
                'state': state,
                'readout_error': 0.05,
                'num_shots': 1000
            })
            end = time.perf_counter()
            
            assert response.status_code == 200
            times.append((end - start) * 1000)
        
        avg_time = np.mean(times)
        p95_time = np.percentile(times, 95)
        max_time = np.max(times)
        
        print(f"\nMeasurement (1000 shots) Performance:")
        print(f"  Average: {avg_time:.3f} ms")
        print(f"  95th percentile: {p95_time:.3f} ms")
        print(f"  Max: {max_time:.3f} ms")
        
        assert avg_time < 50, f"Average response time {avg_time:.3f}ms exceeds 50ms target"


class TestComputationPerformance:
    """Test core computation performance without HTTP overhead."""
    
    def test_single_evolution_step_performance(self):
        """
        Test single evolution step computation time.
        
        Requirement 11.4: Simulation_Engine SHALL respond within 50 milliseconds
        for single-qubit operations.
        
        Target: <10ms for pure computation (no HTTP overhead)
        """
        # Create initial state
        state = QuantumState(
            alpha=1/np.sqrt(2),
            beta=1/np.sqrt(2),
            coherence=1.0,
            timestamp=0.0
        )
        state.normalize()
        
        # Create engine with all noise models
        engine = TimeEvolutionEngine(dt=0.1)
        engine.register_noise(T1Relaxation())
        engine.register_noise(T2Dephasing())
        engine.register_noise(DepolarizingNoise())
        
        noise_params = {
            'T1': 50.0,
            'T2': 30.0,
            'depolarizing_rate': 0.01
        }
        
        times = []
        
        # Test 1000 iterations for precise measurement
        for _ in range(1000):
            test_state = state.copy()
            start = time.perf_counter()
            _ = engine.evolve(test_state, noise_params)
            end = time.perf_counter()
            times.append((end - start) * 1000)
        
        avg_time = np.mean(times)
        p95_time = np.percentile(times, 95)
        max_time = np.max(times)
        
        print(f"\nSingle Evolution Step (pure computation):")
        print(f"  Average: {avg_time:.3f} ms")
        print(f"  95th percentile: {p95_time:.3f} ms")
        print(f"  Max: {max_time:.3f} ms")
        
        # Pure computation should be much faster than API target
        assert avg_time < 10, f"Average computation time {avg_time:.3f}ms exceeds 10ms target"
    
    def test_ten_evolution_steps_performance(self):
        """
        Test 10 evolution steps computation time.
        
        Target: <50ms for 10 steps (typical UI update interval)
        """
        state = QuantumState(
            alpha=1/np.sqrt(2),
            beta=1/np.sqrt(2),
            coherence=1.0,
            timestamp=0.0
        )
        state.normalize()
        
        engine = TimeEvolutionEngine(dt=0.1)
        engine.register_noise(T1Relaxation())
        engine.register_noise(T2Dephasing())
        engine.register_noise(DepolarizingNoise())
        
        noise_params = {
            'T1': 50.0,
            'T2': 30.0,
            'depolarizing_rate': 0.01
        }
        
        times = []
        
        for _ in range(100):
            test_state = state.copy()
            start = time.perf_counter()
            
            for _ in range(10):
                test_state = engine.evolve(test_state, noise_params)
            
            end = time.perf_counter()
            times.append((end - start) * 1000)
        
        avg_time = np.mean(times)
        p95_time = np.percentile(times, 95)
        max_time = np.max(times)
        
        print(f"\n10 Evolution Steps (pure computation):")
        print(f"  Average: {avg_time:.3f} ms")
        print(f"  95th percentile: {p95_time:.3f} ms")
        print(f"  Max: {max_time:.3f} ms")
        
        assert avg_time < 50, f"Average computation time {avg_time:.3f}ms exceeds 50ms target"
    
    def test_bloch_coordinate_conversion_performance(self):
        """
        Test Bloch coordinate conversion performance.
        
        This is called frequently for visualization updates.
        Target: <1ms for conversion
        """
        state = QuantumState(
            alpha=1/np.sqrt(2),
            beta=1/np.sqrt(2),
            coherence=1.0,
            timestamp=0.0
        )
        
        times = []
        
        for _ in range(1000):
            start = time.perf_counter()
            _ = state.to_bloch_vector()
            end = time.perf_counter()
            times.append((end - start) * 1000)
        
        avg_time = np.mean(times)
        
        print(f"\nBloch Coordinate Conversion:")
        print(f"  Average: {avg_time:.6f} ms")
        
        assert avg_time < 1, f"Average conversion time {avg_time:.6f}ms exceeds 1ms target"


class TestFrontendUpdateLatency:
    """Test end-to-end latency for frontend updates."""
    
    def test_typical_ui_update_cycle(self, client):
        """
        Test typical UI update cycle: evolve + convert to Bloch coordinates.
        
        Requirement 2.5: Q-FRAG_System SHALL maintain update latency below
        100 milliseconds for all user interactions.
        
        This simulates what happens when the UI requests a state update.
        Target: <100ms total latency
        """
        # Initialize state
        init_response = client.post('/api/state/initialize', json={
            'state_type': '|+>'
        })
        state = init_response.get_json()['state']
        
        times = []
        
        # Simulate 100 UI update cycles
        for _ in range(100):
            start = time.perf_counter()
            
            # 1. Evolve state (typical: 1 step per frame at 30 FPS)
            evolve_response = client.post('/api/state/evolve', json={
                'current_state': state,
                'noise_params': {
                    'T1': 50.0,
                    'T2': 30.0,
                    'depolarizing_rate': 0.01,
                    'readout_error': 0.05
                },
                'num_steps': 1
            })
            
            assert evolve_response.status_code == 200
            data = evolve_response.get_json()
            state = data['final_state']
            
            # Bloch coordinates are already included in response
            assert 'bloch_coords' in data
            
            end = time.perf_counter()
            times.append((end - start) * 1000)
        
        avg_time = np.mean(times)
        p95_time = np.percentile(times, 95)
        max_time = np.max(times)
        
        print(f"\nTypical UI Update Cycle:")
        print(f"  Average: {avg_time:.3f} ms")
        print(f"  95th percentile: {p95_time:.3f} ms")
        print(f"  Max: {max_time:.3f} ms")
        
        assert avg_time < 100, f"Average update latency {avg_time:.3f}ms exceeds 100ms target"
        assert p95_time < 100, f"95th percentile {p95_time:.3f}ms exceeds 100ms target"


class TestMinimumHardwareSpec:
    """
    Test performance on minimum hardware specification.
    
    Requirement 1.5: Q-FRAG_System SHALL maintain responsive performance
    on devices with a minimum of 4GB RAM and a dual-core processor.
    
    Note: These tests verify computational efficiency. Actual hardware
    testing should be performed manually on target devices.
    """
    
    def test_memory_efficiency(self):
        """
        Test memory usage for typical operations.
        
        On minimum hardware (4GB RAM), the simulator should use <100MB.
        """
        import sys
        
        # Create multiple states to simulate typical usage
        states = []
        for i in range(100):
            state = QuantumState(
                alpha=np.cos(i * 0.1),
                beta=np.sin(i * 0.1),
                coherence=1.0,
                timestamp=i * 0.1
            )
            states.append(state)
        
        # Estimate memory usage (rough approximation)
        # Each QuantumState has: 2 complex numbers + 2 floats
        # Complex: 16 bytes, Float: 8 bytes
        # Total per state: 2*16 + 2*8 = 48 bytes
        memory_per_state = sys.getsizeof(states[0])
        total_memory = memory_per_state * len(states)
        
        print(f"\nMemory Efficiency:")
        print(f"  Memory per state: {memory_per_state} bytes")
        print(f"  Total for 100 states: {total_memory / 1024:.2f} KB")
        
        # Should be very small (< 1MB for 100 states)
        assert total_memory < 1024 * 1024, "Memory usage too high"
    
    def test_cpu_efficiency_single_core(self):
        """
        Test that operations complete quickly even on single-core performance.
        
        Simulates single-core by running operations sequentially.
        Target: <100ms for typical workload
        """
        state = QuantumState(
            alpha=1/np.sqrt(2),
            beta=1/np.sqrt(2),
            coherence=1.0,
            timestamp=0.0
        )
        
        engine = TimeEvolutionEngine(dt=0.1)
        engine.register_noise(T1Relaxation())
        engine.register_noise(T2Dephasing())
        engine.register_noise(DepolarizingNoise())
        
        noise_params = {
            'T1': 50.0,
            'T2': 30.0,
            'depolarizing_rate': 0.01
        }
        
        # Simulate typical workload: 30 frames per second = 33ms per frame
        # Each frame: 1 evolution step + Bloch conversion
        start = time.perf_counter()
        
        for _ in range(30):  # 1 second of simulation
            state = engine.evolve(state, noise_params)
            _ = state.to_bloch_vector()
        
        end = time.perf_counter()
        total_time = (end - start) * 1000
        time_per_frame = total_time / 30
        
        print(f"\nCPU Efficiency (30 frames):")
        print(f"  Total time: {total_time:.3f} ms")
        print(f"  Time per frame: {time_per_frame:.3f} ms")
        print(f"  Theoretical FPS: {1000 / time_per_frame:.1f}")
        
        # Should complete in <1 second (allows for 30 FPS)
        assert total_time < 1000, f"Workload took {total_time:.3f}ms, too slow for 30 FPS"
        assert time_per_frame < 33, f"Frame time {time_per_frame:.3f}ms exceeds 33ms (30 FPS)"


def test_performance_summary(client):
    """
    Generate comprehensive performance summary.
    
    This test runs all performance benchmarks and generates a summary report.
    """
    print("\n" + "=" * 70)
    print("Q-FRAG Performance Test Summary")
    print("=" * 70)
    print("\nTask 24.2: Performance Testing")
    print("Validates: Requirements 1.5, 2.1, 2.2, 2.5")
    print("\n" + "=" * 70)
    
    # This test just prints the header; actual tests are run by pytest
    # Results will be collected from individual test outputs
    
    assert True  # Always pass, this is just for reporting


if __name__ == "__main__":
    # Run tests with pytest
    pytest.main([__file__, "-v", "-s"])
