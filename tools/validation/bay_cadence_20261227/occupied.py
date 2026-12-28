"""Research-only eligibility check, using independent occupied hours at each gauge."""
import copy
import math
import operator

import numpy as np
from fdmr_plugins.transport.assimilate import Assimilation


class Timed(Assimilation):
    def __init__(self,*args,step_s,**kwargs):
        super().__init__(*args,**kwargs)
        step_s=operator.index(step_s)
        if step_s<=0 or 3600%step_s or self.window*step_s%3600:
            raise ValueError("use complete hours on a grid which divides the hour")
        self.steps=3600//step_s

    def innovations(self,r):
        # Preserve every other safety check and the original matched sample means.
        # A shallow view lets the base class evaluate the readings without mutation.
        view=copy.copy(self)
        view.min_share=0.
        d,info=Assimilation.innovations(view,r)
        capacity=self.window//self.steps
        for j,row in enumerate(info):
            bins={(r-k)//self.steps for k,m in self.model.items()
                  if r-self.window<k<=r and math.isfinite(m[j]) and math.isfinite(self.observed[k,j])}
            if len(bins)<self.min_share*capacity:
                info[j]=dict(name=row["name"],readings=row["readings"],left_out="too few hours")
                d[j]=np.nan
            info[j]["occupied_hours"]=len(bins)
        return d,info
