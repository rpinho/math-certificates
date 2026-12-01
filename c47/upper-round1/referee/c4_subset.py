# Run check_c47u C4 cell jobs on a listed subset of knot cells (s-cell I, t-cell J), 6 workers.
import sys
from multiprocessing import Pool
sys.path.insert(0, '.')
import check_c47u as C
if __name__ == '__main__':
  cert = sys.argv[1]
  cells = [tuple(int(z) for z in c.split(',')) for c in sys.argv[2:]]
  P = C.load(cert)
  with Pool(6, initializer=C.init_worker, initargs=(P,)) as pool:
    for x in pool.imap_unordered(C.c4_cell_job, [(I, J, 22) for I, J in cells], chunksize=1):
        print('C4cell', x, flush=True)
