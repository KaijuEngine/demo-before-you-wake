"""Expanded ordinary-control water and portal captures. See voyage.py CLI."""
import voyage


class WaterJourney(voyage.Voyage):
    def snap(self,name,measure=False):
        super().snap(name,measure)
        if name=='00-bath':
            self.steer(0,53)
            super().snap('00-a-ceiling')
            self.steer(0,-37)
            super().snap('00-b-floor')
            self.steer(0,0)
        if name=='01-waterfall':
            self.aim(-1.88,1.5,6.1)
            super().snap('01-a-mouth')
            self.elapsed(.22)
            super().snap('01-b-mouth')
            self.aim(-.51,.36,7.43)
            super().snap('01-c-impact')
            self.steer(0,0)
        if name=='06-wheel':
            self.aim(6,3.7,-1.9)
            super().snap('06-a-mill')
            self.walk(4.88,3.23)
            self.aim(6,3.7,-1.9)
            super().snap('06-b-live')
            self.steer(90,-15)
            super().snap('06-c-aegean',True)
            self.walk(3.58,4.90)
            self.steer(0,0)
        if name=='08-arcade':
            self.steer(24,6)
            super().snap('08-a-fall')


if __name__=='__main__':
    voyage.Voyage=WaterJourney
    voyage.launch()

