"""Check profile changes at a fixed starting view on the actual WebGPU build."""
from voyage import Voyage,launch
def sweep(self):
    self.snap("00-start")
    self.click()
    self.wait(1300)
    for i in range(4):
        key=str(i)+"-quality-"+str(self.state()["quality"])
        self.snap(key,True)
        if i==3:break
        self.press("Escape",460)
        self.until(lambda s:s["mode"]==2,label='pause')
        self.press('5',520)
        self.click()
        self.wait(1000)
if __name__=='__main__':
    Voyage.run=sweep
    launch()
