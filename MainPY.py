from ModifyFunc import file_paths, open_inp_file, chunk, simplify_inp, process_content, save
from OperationMap import name_map
from itertools import chain
from utils import root, target_dir, base_map, other_placeholder
from CSVandLogging import write_keywords


def analyze(file_paths, name="keywords_inps"):
    rows = []
    for path in file_paths:
        name_inp, content = open_inp_file(path)
        row = [v[0] for v in chunk(content).values()]
        row.insert(0, name_inp)
        rows.append(row)
    write_keywords(name, rows)
    print(f"请查看{name}文件")


def simplify(file_paths, root, limit=None):
    if limit:
        file_paths = file_paths[:limit]
    for path in file_paths:
        name, content = open_inp_file(path)
        segs_dict = chunk(content)
        content_list = simplify_inp(segs_dict)
        save(content_list, root, name, target_dir[1])


def modify(file_paths, root):
    for path in file_paths:
        _, content = open_inp_file(path)
        segs_dict = chunk(content)
        for name, map in name_map(path, base_map, **other_placeholder).items():
            processed_segs_dict = process_content(segs_dict, map)
            content_list = list(chain.from_iterable([v for v in processed_segs_dict.values()]))
            save(content_list, root, name, target_dir=target_dir[2])


if __name__ == "__main__":
    modify(file_paths, root)
