"""Small synthetic inputs for the qualification math. No live scene or clock."""
import unittest
from results import peak
from summarize import budgets, VIEWS


def promotion(order):
    rows=[dict(id=1,time=0,width=384,height=384,levels=9.58,format=0x8c43),
          dict(id=2,time=0,width=192,height=192,levels=8.58,format=0x8058),
          # Equal dimensions, different client. Never attribute this to the west zone.
          dict(id=3,time=0,width=192,height=192,levels=8.58,format=0x8058)]
    marks={}
    for i,name in enumerate(order):
        slot,w,l,fmt=(1,1024,11,0x8e8d) if name=='fond' else (2,512,10,0x8e8c)
        now=1+4*i
        tag='cafe:upload:'+name
        marks[tag]=now
        marks['cafe:uploaded:'+name]=now+2
        rows.extend([dict(id=4+i,time=now+1,width=w,height=w,levels=l,format=fmt,mark=tag),
                     dict(released=slot,time=now+1)])
    return dict(storage=rows,marks=marks)


class Qualification(unittest.TestCase):
    def test_pacing_catalog_rejects_changed_missing_and_extra_files(self):
        from benchmark import HERE, check_release
        from results import read
        files = read(HERE/'release-2B.3G.1A.json')['files']
        self.assertEqual(len(files), 57)
        check_release(files)
        for bad in [dict(files, extra='0'*64), {**files, 'index.html': '0'*64},
                    {k:v for k,v in files.items() if k!='index.html'}]:
            with self.assertRaises(SystemExit):
                check_release(bad)

    def test_overlap_depends_on_order(self):
        a=peak(promotion(('fond','grain')))
        b=peak(promotion(('grain','fond')))
        self.assertEqual(a['resident'],1747680)
        self.assertEqual(b['resident'],a['resident'])
        self.assertEqual(a['estimatedPeak'],786424+196600+1398128)
        self.assertEqual(b['estimatedPeak'],786424+1747680)

    def test_missing_release_cannot_claim_a_peak(self):
        data=promotion(('fond','grain'))
        data['storage'].pop()
        with self.assertRaises(ValueError):peak(data)

    def test_double_storage_does_not_pass(self):
        data=promotion(('fond','grain'))
        data['storage'].insert(-1,dict(data['storage'][-2]))
        with self.assertRaises(ValueError):peak(data)

    def test_camera_and_trial_outliers_remain_visible(self):
        rows={k+'-'+v:dict(gpu=12,gpu95=15.5,p99=17,p99Series=[17,17,17],calls=95,triangles=300000)
              for k in 'BW' for v in VIEWS}
        rows['W-Pastry'].update(gpu=12.8,triangles=325000,p99Series=[17,20,17])
        checks=budgets(rows,dict(added=dict(textureEstimate=0,essential=0,deferred=0)))
        for k in ['gpu95','delta','everyP99']:self.assertFalse(checks[k]['pass'],k)
        for k in ['cameraDelta','p99','triangles']:self.assertTrue(checks[k]['pass'],k)


if __name__=='__main__':unittest.main()
