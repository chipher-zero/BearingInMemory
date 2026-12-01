"""Offline two-count bearing decoder; no decoder weights enter the ternary bank."""
import numpy as np


def predict(calibration,angles,observations):
    """Gaussian template posterior mean, fitted using calibration trials only.

    Inputs: trial x angle x [left_count,right_count]. One pooled 2x2 residual
    covariance is regularised by 0.25 count^2 per channel. No sign or monotonic
    response is assumed. The returned estimate uses only the two output counts.
    """
    x=np.asarray(calibration,dtype=float)
    mu=x.mean(axis=0)
    residual=(x-mu).reshape(-1,2)
    cov=residual.T@residual/max(1,len(residual)-1)+.25*np.eye(2)
    inv=np.linalg.inv(cov)
    obs=np.asarray(observations,dtype=float)
    delta=obs[...,None,:]-mu
    distance=np.einsum('...ai,ij,...aj->...a',delta,inv,delta)
    weight=np.exp(-.5*(distance-distance.min(axis=-1,keepdims=True)))
    return weight@np.asarray(angles,dtype=float)/weight.sum(axis=-1)


def decode(calibration,angles,observations,test_angles):
    global_pred=predict(calibration,angles,observations)
    conditional=np.empty(global_pred.shape)
    for sign in [-1,1]:
        source=np.asarray(angles)*sign>0
        target=np.asarray(test_angles)*sign>0
        conditional[:,target]=predict(calibration[:,source],np.asarray(angles)[source],observations[:,target])
    return global_pred,conditional


def errors(global_pred,conditional,angles):
    target=np.asarray(angles)[None,:]
    absolute=np.abs(global_pred-target)
    within=np.abs(conditional-target)
    result=dict(global_mae_deg=float(absolute.mean()),within_side_mae_deg=float(within.mean()),
        loss=float(.5*(absolute.mean()+within.mean())),p90_absolute_error_deg=float(np.quantile(absolute,.9)),
        within_5deg_fraction=float(np.mean(absolute<=5)),
        correct_side_fraction=float(np.mean(global_pred*target>0)))
    for name,mask in [('negative',np.asarray(angles)<0),('positive',np.asarray(angles)>0)]:
        result[name+'_global_mae_deg']=float(absolute[:,mask].mean())
        result[name+'_within_side_mae_deg']=float(within[:,mask].mean())
    return result


def cross_validated(counts,angles):
    if len(counts)<3:raise ValueError('At least three schedules required for held-schedule validation')
    global_pred=np.empty(counts.shape[:2]);conditional=np.empty_like(global_pred)
    for i in range(len(counts)):
        calibration=np.delete(counts,i,axis=0)
        a,b=decode(calibration,angles,counts[i:i+1],angles)
        global_pred[i]=a[0];conditional[i]=b[0]
    return errors(global_pred,conditional,angles)
