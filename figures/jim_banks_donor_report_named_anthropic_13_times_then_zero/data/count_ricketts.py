"""Pete Ricketts for Senate, report for July to September 2024: the entries that name Union Pacific, in three versions, out of the FEC's raw files.
python3 -IB data/count_ricketts.py FOLDER     FOLDER holds 1828329.fec, 1968453.fec and 1980861.fec
An entry is found again by its transaction number. No donor's name is printed."""
import sys
from count_banks import core, DAY, DOLLARS, EMPLOYER, FIRST, JOB, LAST, lines, usd

VERSIONS = (('1828329', 'first version'), ('1968453', 'version of April 17, 2026'), ('1980861', 'version of June 2, 2026'))
HEAD = ['fec_number', 'version', 'entries', 'donors', 'dollars', 'employer', 'filing_program']


def table(folder):
    first = lines(folder, VERSIONS[0][0])
    hit = [k for k, v in first.items() if 'UNION PACIFIC' in v[EMPLOYER].upper()]
    out = []
    for number, name in VERSIONS:
        now = lines(folder, number)
        for k in hit:
            if any(first[k][i] != now[k][i] for i in (LAST, FIRST, DAY, DOLLARS, JOB)):
                raise ValueError('something else changed')
        names = {now[k][EMPLOYER].upper() for k in hit}
        if len(names) != 1 or (number != VERSIONS[0][0] and any('UNION PACIFIC' in v[EMPLOYER].upper() for v in now.values())):
            raise ValueError('more than one employer, or the name is still there')
        with open(f'{folder}/{number}.fec', encoding='latin1') as f:
            program = f.readline().split('\x1c')[3]
        out.append((number, name, str(len(hit)), str(len({(now[k][LAST], now[k][FIRST]) for k in hit})), usd(sum(float(now[k][DOLLARS]) for k in hit)), names.pop(), program))
    return HEAD, out


def retired(folder):
    """the entries that read RETIRED in the first version and PEARSON & ASSOCIATES in the version of April 17, 2026"""
    first, april, june = (lines(folder, n) for n, _ in VERSIONS)
    hit = [k for k, v in first.items() if k in april and core(v[EMPLOYER]) == 'RETIRED' and core(april[k][EMPLOYER]) == 'PEARSON ASSOCIATES']
    jobs = {april[k][JOB].upper() for k in hit}
    if len(jobs) != 1:
        raise ValueError('more than one job')
    still = sum(core(june[k][EMPLOYER]) == 'PEARSON ASSOCIATES' for k in hit)
    head = ['employer_first_version', 'employer_april_17_2026', 'job_april_17_2026', 'entries', 'donors', 'entries_unchanged_june_2_2026']
    return head, [('RETIRED', 'PEARSON & ASSOCIATES', jobs.pop(), str(len(hit)), str(len({(first[k][LAST], first[k][FIRST]) for k in hit})), str(still))]


if __name__ == '__main__':
    for row in table(sys.argv[1])[1] + retired(sys.argv[1])[1]:
        print(*row, sep='\t')
