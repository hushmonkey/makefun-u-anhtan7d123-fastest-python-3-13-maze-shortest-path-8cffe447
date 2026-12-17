#!/usr/bin/env python3.13
import sys
import os
from collections import deque
from array import array

def solve_maze(grid: bytes, width: int, height: int, start: int, end: int) -> int:
    """Bidirectional BFS on padded byte grid. Returns distance or -1."""
    stride = width + 2
    total_size = stride * (height + 2)
    
    # Distance arrays: 0xFFFFFFFF = unvisited (using 32-bit unsigned int)
    UNVISITED = 0xFFFFFFFF
    dist_start = array('I', [UNVISITED]) * total_size
    dist_end = array('I', [UNVISITED]) * total_size
    
    dist_start[start] = 0
    dist_end[end] = 0
    
    q_start = deque([start])
    q_end = deque([end])
    
    offsets = (-stride, stride, -1, 1)
    
    while q_start and q_end:
        # Expand smaller queue
        if len(q_start) <= len(q_end):
            for _ in range(len(q_start)):
                pos = q_start.popleft()
                d = dist_start[pos]
                nd = d + 1
                for off in offsets:
                    np = pos + off
                    if grid[np] != 35:  # not wall '#'
                        if dist_start[np] == UNVISITED:
                            dist_start[np] = nd
                            q_start.append(np)
                        if dist_end[np] != UNVISITED:
                            return dist_start[np] + dist_end[np]
        else:
            for _ in range(len(q_end)):
                pos = q_end.popleft()
                d = dist_end[pos]
                nd = d + 1
                for off in offsets:
                    np = pos + off
                    if grid[np] != 35:
                        if dist_end[np] == UNVISITED:
                            dist_end[np] = nd
                            q_end.append(np)
                        if dist_start[np] != UNVISITED:
                            return dist_start[np] + dist_end[np]
    return -1


def main():
    input_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    output_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    
    in_files = [f for f in os.listdir(input_dir) if f.endswith('.in')]
    if not in_files:
        return
    in_file = os.path.join(input_dir, in_files[0])
    out_file = os.path.join(output_dir, in_files[0].replace('.in', '.out'))
    
    data = open(in_file, 'rb').read()
    if not data:
        open(out_file, 'w').close()
        return
    
    mazes = data.split(b'\n\n')
    results = []
    
    for maze_bytes in mazes:
        if not maze_bytes:
            continue
        lines = maze_bytes.split(b'\n')
        if lines and not lines[-1]:
            lines = lines[:-1]
        if not lines:
            continue
        
        height = len(lines)
        width = len(lines[0])
        stride = width + 2
        
        grid = bytearray(b'#' * stride * (height + 2))
        start = end = -1
        
        for r, line in enumerate(lines):
            row_start = (r + 1) * stride + 1
            grid[row_start:row_start + width] = line
            s_idx = line.find(b'S')
            if s_idx >= 0:
                start = row_start + s_idx
            e_idx = line.find(b'E')
            if e_idx >= 0:
                end = row_start + e_idx
        
        if start >= 0 and end >= 0:
            dist = solve_maze(grid, width, height, start, end)
        else:
            dist = -1
        results.append(str(dist))
    
    open(out_file, 'w').write('\n'.join(results) + '\n')


if __name__ == '__main__':
    main()