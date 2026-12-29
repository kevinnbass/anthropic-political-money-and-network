"""Picture 3, the order sheet: one column a person, one row a name, the dollars in the cell. The drawing stands in draw_boxes.py."""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from evidence import ROOT, require
import draw_boxes


def render():
    return draw_boxes.files(3, draw_boxes.draw('B'))


if __name__ == '__main__':
    require(sys.argv[1:] == ['--write'], 'Use draw_list.py --write')
    for name, image in render().items():
        image.save(ROOT/name)
        print(name, image.size)
