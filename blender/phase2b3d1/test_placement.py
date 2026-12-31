import unittest
from placement import Solid,contact,overlap_xy,upper,pairs,inspect_pair


def tile(name,x=0,y=0,z=0):
    return Solid(name,[(x,y,z),(x+1,y,z),(x,y+1,z)],[(0,1,2)])


class PhysicalTests(unittest.TestCase):
    def setUp(self):
        self.board=tile('shelf')
        self.base=tile('fixture',.2,.2)

    def test_floating_and_penetration(self):
        classify=lambda obj:contact(obj,[self.board])['status']
        self.assertEqual(classify(self.base),'pass')
        self.assertEqual(classify(self.base.shifted(z=.009)),'floating')
        self.assertEqual(classify(self.base.shifted(z=-.006)),'penetration')

    def test_empty_corner_within_bounds(self):
        self.assertEqual(contact(tile('cup',.8,.8),[self.board])['status'],'unsupported')
        self.assertLess(overlap_xy(self.board,tile('book',.8,.8)),0)

    def test_tilted_support(self):
        self.board.vertices[1]=(1,0,.4)
        self.assertAlmostEqual(upper(self.board,.25,.25),.1)
        self.assertEqual(contact(self.base,[self.board],points=[(.25,.25,.1)])['status'],'pass')

    def test_stacked(self):
        self.assertEqual(contact(tile('cup',.25,.25,.015),[self.board,self.base.shifted(z=.015)])['support'],'fixture')

    def test_overhanging_cover(self):
        # No corner of the larger, upper book is vertically above the small one.
        small=Solid('lower',[(.2,.2,0),(.6,.2,0),(.2,.6,0)],[(0,1,2)])
        upperBook=tile('cover')
        self.assertEqual(contact(upperBook,[small])['support'],'lower')
        self.assertEqual(contact(upperBook.shifted(z=.015),[small])['status'],'floating')

    def test_mount(self):
        for kind in ('wall','suspended'):
            args=dict(kind=kind,points=[(1,0,1)],anchor=(1,0,1))
            self.assertEqual(contact(self.base,[],**args)['status'],'pass')
            args['anchor']=(1,0,1.02)
            self.assertEqual(contact(self.base,[],**args)['status'],'detached')

    def test_deliberate_clearance_and_joint(self):
        self.assertEqual(contact(self.base.shifted(z=.012),[self.board],kind='offset',offset=.012)['status'],'pass')
        self.assertEqual(contact(self.base.shifted(z=-.012),[self.board],kind='inset',depth=.013)['status'],'pass')

    def test_pair_narrow_phase(self):
        self.assertIsNone(inspect_pair(self.board,self.base,lambda a,b:0))
        self.assertEqual(inspect_pair(self.board,self.base,lambda a,b:2)['status'],'review')


if __name__=='__main__':
    unittest.main()
