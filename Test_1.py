from matplotlib.image import imsave
import numpy as np

# Input  : a np.array( dim_X, dim_Y, dim_T) with float values indicating probability of background (values near -1) or root (values near 1)
# Output : a np.array( dim_X, dim_Y ) with integer values indicating for each pixel (x,y) the root apparition time from 1 to max_time, or zero if no_root
def compute_apparition_time_from_2d_time_sequence_of_root_probabilities_estimated_by_the_CNN(time_sequence):
    N_times=np.shape(time_sequence)[2]

    # The filter_bank is a list of signal models corresponding to apparition of a root, computed for each target time
    filter_bank=np.array([[[[ (j*2-1) if(j<2) else (-1+2*int( i>(j-2))) for j in range(N_times+1)] for i in range(N_times)] ] ])

    # Here is a visual example of the filter in charge of detection of root appearing at the third timepoint
    print("This filter detects root appearing at the third timepoint : "+str(filter_bank[0,0,:,3]))

    # The broadcasted element-wise dotproduct sum(data-mult-bank filter) try all the filters of the bank for each pixel to estimate the likelihood 
    # of a root apparition at each target time. Then we use argmax function to select the index of the filter which gave the highest response
    return np.argmax(np.sum( np.multiply(data,filter_bank),axis=2),axis=2)


# Test of the function on a simple root growing downwards on the third column of the hypermatrix
N_times=5
data=np.array([[[[ 1 if (col==2 and lig<=tim) else -1 ] for tim in range(N_times)] for col in range(N_times+2)] for lig in range(N_times+3)]  )
#a=data[1,:,:].squeeze()
#print(a)
#exit()
#print("Computation results :\n"+str(compute_apparition_time_from_2d_time_sequence_of_root_probabilities_estimated_by_the_CNN(data)))


import numpy as np
import matplotlib.pyplot as plt
# Input  : a np.array( dim_X, dim_Y, dim_T) with float values indicating probability of background (values near -1) or root (values near 1)
# Output : a np.array( dim_X, dim_Y ) with integer values indicating for each pixel (x,y) the root apparition time from 1 to max_time, or zero if no_root
def compute_apparition_time_from_2d_time_sequence_of_root_probabilities_estimated_by_the_CNN(time_sequence):
    N_times=np.shape(time_sequence)[0]

    # The filter_bank is a list of signal models corresponding to apparition of a root, computed for each target time
    filter_bank=np.array([[[[ (j*2-1) if(j<2) else (-1+2*int( i>(j-2)))  for j in range(N_times+1)] for i in range(N_times)] ] ])  # F T Y X
    print(N_times)
    print(np.shape(filter_bank))
    filter_bank=np.array([[[[ (j*2-1) if(j<2) else (-1+2*int( i>(j-2)))  for j in range(N_times+1)] ] ] for i in range(N_times)] )  # F Y X T
    print(np.shape(filter_bank))
    # Here is a visual example of the filter in charge of detection of root appearing at the third timepoint
    print("This filter detects root appearing at the third timepoint : "+str(filter_bank[:,0,0,3]))

    # The broadcasted element-wise dotproduct sum(data-mult-bank filter) try all the filters of the bank for each pixel to estimate the likelihood 
    # of a root apparition at each target time. Then we use argmax function to select the index of the filter which gave the highest response
    return np.argmax(np.sum( np.multiply(time_sequence,filter_bank),axis=0),axis=2)


# Test of the function on a simple root growing downwards on the third column of the hypermatrix
#N_times=5
#data=np.array([[[[ 1 if (col==2 and lig<=tim) else -1 ] for col in range(N_times+2)] for lig in range(N_times+3)] for tim in range(N_times)] )
data=np.load('/home/rfernandez/Bureau/A_Test/RSML/Thibault/result1.npy')
print(np.shape(data))
print(np.min(data))
print(np.max(data))
    
plt.imsave('/home/rfernandez/Bureau/A_Test/RSML/Thibault/data.png', data)
if(False):
    data=np.load('/home/rfernandez/Bureau/A_Test/RSML/Thibault/result1.npy')
    plt.imsave('/home/rfernandez/Bureau/A_Test/RSML/Thibault/data.png', data[:,:])
    data= np.expand_dims(data,axis=3)
    #data=2*(data/255.0)-1
    print(np.shape(data))
    #data2d=compute_apparition_time_from_2d_time_sequence_of_root_probabilities_estimated_by_the_CNN(data)
    #np.save('/home/rfernandez/Bureau/A_Test/RSML/Thibault/restest.npy',data2d)
    data2d=np.load('/home/rfernandez/Bureau/A_Test/RSML/Thibault/restest.npy')
    print()
    print(np.shape(data2d))
    a=data[10,500:510,500:510,0]
    print(np.histogram(data,bins=5))
    plt.imsave('/home/rfernandez/Bureau/A_Test/RSML/Thibault/data.png', data[0,:,:,0])
