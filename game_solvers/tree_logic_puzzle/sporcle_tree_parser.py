from bs4 import BeautifulSoup
from io import StringIO
import re
import json
import numpy as np
from game_solvers.request_handler import get_page
from game_solvers.logger import LOG
from game_solvers.sporcle_parser import download_sporcle_games

TREE_SEARCH_STR = "Trees Logic Puzzle"

def parse_tree_game_page(url: str) -> np.ndarray:
    """Parses a single Tree logic puzzle from a url"""
    LOG.info(f"Querying page: {url}")
    page_text = get_page(f"{url}")
    soup = BeautifulSoup(StringIO(page_text), "html.parser")
    scripts_js = soup.find_all("script", {"type": "text/javascript"})

    for script in scripts_js:
        if "payload" in script.text and "allCells" in script.text:
            break
        
    # Extract the JavaScript variable
    pattern = r"window\._payload\s*=\s*(\{.*\})"
    match = re.search(pattern, script.text, re.DOTALL)

    if not match:
        raise ValueError("Could not find window._payload in page.")
    
    json_str = match.group(1)
    json_info = json.loads(json_str)
    col_count = json_info["colCount"]
    row_count = json_info["rowCount"]
    svg_info = list(json_info["allGlyphs"].values())
    # Assuming we can append, first instruction should be M(ove)
    svg_path = [cmd for path in svg_info for cmd in path['path']]

    # Parse svg path and return coordinate to polygon_id
    coord_to_polygons = parse_svg_path(svg_path, col_count, row_count)

    # Create an ordered list of unique colours (preserves insertion order)
    square_colours = list(dict.fromkeys(coord_to_polygons.values()))

    # Determine grid size

    # Initialize the grid with None
    grid = np.full((row_count, col_count), None, dtype=object)

    # Fill the grid with indices based on colour
    for coord, colour in coord_to_polygons.items():
        try:
            index = square_colours.index(colour)
        except ValueError:
            raise ValueError(f"Colour {colour} not found in square_colours list!")
        grid[coord] = index
    return grid


def parse_svg_path(svg_path: list, num_cols: int, num_rows: int) -> dict:
    """Process an SVG path and identify groups.
    
    Identify groups by those enclosed fully by the svg path.

    Returns dict of coordinate to "group_id"
    """
    h_walls, v_walls = get_boundary_squares(svg_path)
    grid = np.full((num_rows, num_cols), np.nan)

    not_assigned = np.isnan(grid)
    shape_id = 0
    while not_assigned.any():
        # pick any coord not assigned
        # [y, x]
        coords = np.argwhere(not_assigned)[0].tolist()[::-1]
        # Now we 'walk' until we have the full shape.
        shape_coords = get_shape(grid, h_walls, v_walls, (coords[1], coords[0]))
        for shape in shape_coords:
            grid[shape] = shape_id
        shape_id += 1
        not_assigned = np.isnan(grid)
    
    # Now return as a dict
    return {
        (y, x): grid[y, x]
        for y in range(grid.shape[0])
        for x in range(grid.shape[1])
    }

def get_shape(grid: np.array, h_walls: list, v_walls: list, start_coord: tuple) -> list[tuple]:
    """Get the shape by walking until blocked

    Can only move vertical / horizontal
    Not through walls or non-empty shapes
    """
    def get_next_options(grid: np.array, current_coord: tuple) -> list:
        max_size = grid.shape[0]
        # All left, right, up, down
        options = [
            (current_coord[0], current_coord[1] + 1), (current_coord[0], current_coord[1] - 1),
            (current_coord[0] + 1, current_coord[1]), (current_coord[0] - 1, current_coord[1])
        ]
        # in bounds only
        options = [o for o in options if 0 <= o[0] < max_size and 0 <= o[1] < max_size]
        # Not already another shape
        options = [o for o in options if np.isnan(grid[o])]
        # Not going through walls
        final_options = []
        for o in options:
            y_dir = o[0] - current_coord[0]
            if y_dir == 0:
                # We are moving horizontally - need to check for vertical walls
                wall_to_check = (o[0], max(o[1], current_coord[1]))
                if wall_to_check in v_walls:
                    continue
                else:
                    final_options.append(o)
            else:
                wall_to_check = (max(o[0], current_coord[0]), o[1])
                if wall_to_check in h_walls:
                    continue
                else:
                    final_options.append(o)
        return final_options

    shape = {start_coord}
    options = get_next_options(grid, start_coord)
    while options:
        next_option = options.pop()
        if next_option in shape:
            continue
        shape.add(next_option)
        new_options = get_next_options(grid, next_option)
        options.extend(new_options)
    return shape


def get_boundary_squares(svg_path: list) -> list:
    """Get coords of all boundaries
    
    Note: Coords are always the upper left most
    """
    h_walls = set()
    v_walls = set()
    current_square = None
    for svg_instruction, x, y in svg_path:
        x = int(x)
        y = int(y)
        if svg_instruction == "M":
            current_square = (y, x)
        elif svg_instruction == "L":
            if not current_square:
                raise Exception("No current square set, cannot draw line")
            y_dir = y - current_square[0]
            x_dir = x - current_square[1]
            if y_dir == 0:  # horizontal move
                # from x to current[square1]
                x_vals = sorted(list(range(min(x, current_square[1]), max(x, current_square[1]))))
                for x_val in x_vals:
                    h_walls.add((current_square[0], x_val))

            elif x_dir == 0:  # vertical move
                y_vals = sorted(list(range(min(y, current_square[0]), max(y, current_square[0]))))
                for y_val in y_vals:
                    v_walls.add((y_val, current_square[1]))
            current_square = (y, x)
        else:
            raise ValueError(f"Unknown svg_instruction: {svg_instruction}")
    return h_walls, v_walls

if __name__ == "__main__":
    download_sporcle_games(TREE_SEARCH_STR, parse_tree_game_page, "tree_logic_puzzles")