# maze_solver_backend.py
from flask import Flask, request, jsonify
from flask_cors import CORS
import heapq
from collections import deque

app = Flask(__name__)
CORS(app)

class MazeSolver:
    def __init__(self, grid, start, end):
        self.grid = grid
        self.rows = len(grid)
        self.cols = len(grid[0])
        self.start = start
        self.end = end
        # Directions: Up, Right, Down, Left
        self.directions = [(-1, 0), (0, 1), (1, 0), (0, -1)]
    
    def is_valid(self, row, col):
        return (0 <= row < self.rows and 
                0 <= col < self.cols and 
                self.grid[row][col] == 0)
    
    def bfs(self):
        """Breadth-First Search - Guarantees shortest path"""
        queue = deque([(self.start, [self.start])])
        visited = {self.start}
        visited_order = [self.start]
        
        while queue:
            (row, col), path = queue.popleft()
            
            if (row, col) == self.end:
                return {
                    'path': path,
                    'visited': visited_order,
                    'algorithm': 'BFS',
                    'path_length': len(path),
                    'nodes_explored': len(visited_order)
                }
            
            for dr, dc in self.directions:
                new_row, new_col = row + dr, col + dc
                if self.is_valid(new_row, new_col) and (new_row, new_col) not in visited:
                    visited.add((new_row, new_col))
                    visited_order.append((new_row, new_col))
                    queue.append(((new_row, new_col), path + [(new_row, new_col)]))
        
        return None
    
    def heuristic(self, pos):
        """Manhattan distance for A*"""
        return abs(pos[0] - self.end[0]) + abs(pos[1] - self.end[1])
    
    def astar(self):
        """A* Search - Efficient with heuristic"""
        # Priority queue: (f_score, counter, position, path)
        counter = 0
        open_set = [(self.heuristic(self.start), counter, self.start, [self.start])]
        g_score = {self.start: 0}
        visited = set()
        visited_order = []
        
        while open_set:
            f, _, current, path = heapq.heappop(open_set)
            
            if current in visited:
                continue
            
            visited.add(current)
            visited_order.append(current)
            
            if current == self.end:
                return {
                    'path': path,
                    'visited': visited_order,
                    'algorithm': 'A*',
                    'path_length': len(path),
                    'nodes_explored': len(visited_order)
                }
            
            row, col = current
            for dr, dc in self.directions:
                new_row, new_col = row + dr, col + dc
                neighbor = (new_row, new_col)
                
                if not self.is_valid(new_row, new_col) or neighbor in visited:
                    continue
                
                tentative_g = g_score[current] + 1
                
                if neighbor not in g_score or tentative_g < g_score[neighbor]:
                    g_score[neighbor] = tentative_g
                    f_score = tentative_g + self.heuristic(neighbor)
                    counter += 1
                    heapq.heappush(open_set, (f_score, counter, neighbor, path + [neighbor]))
        
        return None

@app.route('/solve', methods=['POST'])
def solve_maze():
    data = request.json
    grid = data.get('grid', [])
    start = tuple(data.get('start', [0, 0]))
    end = tuple(data.get('end', [0, 0]))
    algorithm = data.get('algorithm', 'bfs')
    
    if not grid:
        return jsonify({'error': 'No grid provided'}), 400
    
    solver = MazeSolver(grid, start, end)
    
    if algorithm.lower() == 'bfs':
        result = solver.bfs()
    elif algorithm.lower() == 'astar':
        result = solver.astar()
    else:
        return jsonify({'error': 'Unknown algorithm. Use "bfs" or "astar"'}), 400
    
    if result is None:
        return jsonify({'error': 'No path found'}), 404
    
    # Convert tuples to lists for JSON serialization
    result['path'] = [list(p) for p in result['path']]
    result['visited'] = [list(v) for v in result['visited']]
    
    return jsonify(result)

@app.route('/generate', methods=['POST'])
def generate_maze():
    """Generate a random maze using recursive backtracking"""
    data = request.json or {}
    rows = data.get('rows', 15)
    cols = data.get('cols', 15)
    
    # Initialize grid with walls (1)
    grid = [[1 for _ in range(cols)] for _ in range(rows)]
    
    def carve(r, c):
        grid[r][c] = 0
        directions = [(-2, 0), (2, 0), (0, -2), (0, 2)]
        import random
        random.shuffle(directions)
    
        for dr, dc in directions:
            nr, nc = r + dr, c + dc
            if 0 < nr < rows-1 and 0 < nc < cols-1 and grid[nr][nc] == 1:
                grid[r + dr//2][c + dc//2] = 0
                carve(nr, nc)
    
    # Start carving from (1,1)
    carve(1, 1)
    
    # Ensure start and end are open
    grid[1][1] = 0
    grid[rows-2][cols-2] = 0
    
    return jsonify({
        'grid': grid,
        'start': [1, 1],
        'end': [rows-2, cols-2]
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)