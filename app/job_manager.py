import threading, concurrent.futures, time

class JobManager:
    def __init__(self, max_workers=8):
        self.executor = concurrent.futures.ThreadPoolExecutor(max_workers=max_workers)
        self.jobs = {}   # job_id -> {'total':N, 'done':M, 'futures':[...], 'lock':Lock}
        self._id = 0
        self._lock = threading.Lock()

    def new_job(self, total):
        with self._lock:
            self._id += 1
            jid = self._id
        self.jobs[jid] = {'total': total, 'done': 0, 'futures': [], 'lock': threading.Lock()}
        return jid

    def submit(self, fn, *args, job_id=None, **kwargs):
        fut = self.executor.submit(self._wrap, job_id, fn, *args, **kwargs)
        self.jobs[job_id]['futures'].append(fut)
        return fut

    def submit_bulk(self, job_id, futures):
        # nothing extra needed, kept for API compat
        pass

    def _wrap(self, job_id, fn, *args, **kwargs):
        try:
            return fn(*args, **kwargs)
        finally:
            j = self.jobs.get(job_id)
            if j:
                with j['lock']:
                    j['done'] += 1

    def progress(self, job_id):
        j = self.jobs.get(job_id, {'total':0,'done':0})
        total, done = j['total'], j['done']
        percent = 0
        if total:
            percent = int((done/total)*100)
        return {'total': total, 'done': done, 'percent': percent}

job_manager = JobManager()
