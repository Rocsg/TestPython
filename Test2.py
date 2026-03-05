# This function generate a CSV file containing a list of profile of team members with the number of teamates as an input
#In the first column, the name of the team member is written. It is a random string
#In the second column, the birthdate of the team member is written. It is a random date between 1955 and 2000
#In the third column, the gender of the team member is written. It can be (M)ale or (F)emale
def generate_csv_file(nb_teamates,path_to_csv_file):
    import random
    import datetime
    import csv
    import string
    import os
    import numpy as np
    import matplotlib.pyplot as plt
    import seaborn as sns
    import pandas as pd
    #Clean the existing figures by closing the plots
    plt.close('all')

    # Generate a random string of length 8
    def random_string(stringLength=8):
        letters = string.ascii_lowercase
        return ''.join(random.choice(letters) for i in range(stringLength))

    # Generate a random date between 1955 and 2000. The format is dd/mm/yyyy.
    #The data should appear to be statistaclly two more likely to be born in the 80s than in the other decades
    def random_date(start, end):
        day=random.randint(1, 28)
        month=random.randint(1, 12)
        input=random.randint(0,1000)
        if(input<333):
            year=1958+input/333*5
            return (""+str(day)+"/"+str(month)+"/"+str(int(year)))
        if(input<600):
            year=1963+(input-333)/267*10
            return (""+str(day)+"/"+str(month)+"/"+str(int(year)))
        if(input<700):
            year=1973+(input-600)/100*10
            return (""+str(day)+"/"+str(month)+"/"+str(int(year)))
        year=1983+(input-700)/300*20

        return (""+str(day)+"/"+str(month)+"/"+str(int(year)))

    def format_tab(data):
        for i in range(1,len(data)):
            data[i].append((datetime.datetime.now()-datetime.datetime.strptime(data[i][1], "%d/%m/%Y")).days/365)
        #Convert this list into a numpy array of N lines and 4 columns
        data_out=np.zeros((len(data),2))
        for i in range(1,len(data)):
            if(data[i][2]=="M"):
                data_out[i][0]=0
            else:
                data_out[i][0]=1
            data_out[i][1]=int(data[i][3])
        print(data_out)
        return data_out

    def generate_hists(data,bins):
        #Add a fourth column to the data, containing the age of each team member
 
        #generate the age distribution for females according to the binning values but without plotting it
        age=[]
        for i in range(1,len(data)):
            if data[i][0]==1:
                age.append(data[i][1])
        #generate the distribution, but without displaying it. It is stored in the variable vals
        vals=plt.hist(age,  bins,orientation='horizontal',histtype='step',color='red')
        valsF=vals[0]
    
        #Do the same for males
        age=[]
        for i in range(1,len(data)):
            if data[i][0]==0:
                age.append(data[i][1])
        vals=plt.hist(age,  bins,orientation='horizontal',histtype='step',color='blue')
        valsM=vals[0]

        #Close all the plots
        plt.close('all')
        print("ok")
        return valsM,valsF

    #Generate the gender of the team member
    def random_gender():
        if random.randint(0, 1)==0:
            return "M"
        else:
            return "F"

    def random_gender_numerical():
        return random.randint(0, 1)

    #Generate the age of the team member
    #The value should have 0.7 probability to be between 25 and 35, 0.2 probability to be between 36 and 45, and 0.1 probability to be between 46 and 55
    def random_age_recruited():
        random.seed()
        input=random.randint(0,1000)
        if(input<700):
            return int(20+15*input*1.0/700)
        if(input>=900):
            return int(46+10*(input*1.0-900)/100)
        return int(36+10*(input*1.0-700)/200)

    
    def simulate(data,n_years,n_recrutement):
        data_tmp=data
        for i in range(n_years):
            print("Simulating one year "+str(len(data_tmp)))
            data_tmp=simulate_one_year(data_tmp,n_recrutement)
        return data_tmp
    
    #Simulate the evolution of the population for one year
    #The input is the data of the current year
    #The output is the data of the next year
    #The evolution is based on the following assumptions:
    # - when somebody have more that 70 years old (value of the fourth column), he leave the list
    # - each year, 10 people are added to the list, 5 male and 5 female (indicated as M or F in the third column)
    def simulate_one_year(data,n_recrutement):
        #Aging
        #Each value at the second column is incremented by 1
        data[:,1]=data[:,1]+1

        #Depart a la retraite
        #Each line where the value at the fourth column is greater than 70 is removed
        filtered_data = depart_a_la_retraite(np.array(data,dtype=int),70)

        #Recruitment
        #We add 10 lines with random string in first column, random string in second column, random gender (M or F) in the third, and random age between 25 and 35 in the fourth column
        for i in range(n_recrutement):
            randage=int(random_age_recruited())
            new_val=[random_gender_numerical(), randage]
            #Add to the numpy array data a new line containing the new value
            filtered_data=np.vstack([filtered_data,new_val])
        return filtered_data
    
    
    def depart_a_la_retraite(data,age_retraite):
        filtered_rows = []
        for row in data:
            if row[1] < 65:
                filtered_rows.append(row)
        return np.array(filtered_rows)

    # generate the csv file
    with open(path_to_csv_file, 'w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(["Name","Birthdate"])
        for i in range(nb_teamates):
            writer.writerow([random_string(), random_date(1955,2000), random_gender()]) 
    # read the csv file
    with open(path_to_csv_file, newline='') as csvfile:
        datat = list(csv.reader(csvfile))

    # compute the ages
    data=format_tab(datat)
    data=np.array(data,dtype=int)
    print(np.shape(data))
    print (data.dtype)

    #generate an array containing the binnning values for the age distribution. It goes from 20 to 70 years old, by bins of 2 years
    bin_size=5
    bins=np.arange(20, 75, 5)

    #generate an array with the same length minus 1 that gives the center of bins 
    bins_center=bins[:-1]+bin_size/2

 
    #Generate histogram, simulate, and generate the futur histogram
    valsF2023,valsM2023=generate_hists(data,bins)
    print(valsF2023)
    print(valsM2023)
    n_years_simulation=5
    n_recrutement=10
    data_2=simulate(data,n_years_simulation,n_recrutement)
    n_years_simulation=20
    n_recrutement=10
    data_2=simulate(data_2,n_years_simulation,n_recrutement)
    valsFnext,valsMnext=generate_hists(data_2,bins)
    print(valsFnext)
    print(valsMnext)




    large = 22; med = 16; small = 12
    params = {'axes.titlesize': large,
          'legend.fontsize': med,
          'figure.figsize': (16, 10),
          'axes.labelsize': med,
          'axes.titlesize': med,
          'xtick.labelsize': med,
          'ytick.labelsize': med,
          'figure.titlesize': large}
    plt.rcParams.update(params)
    plt.rcParams["figure.figsize"] = (15, 8)

     # Set the figure size and create subplots
    fig, (ax1, ax2) = plt.subplots(ncols=2, sharey=True, figsize=(10, 5))
    ax1.invert_xaxis()
 
    # Create horizontal bar charts for males and females
    ax1.barh(bins_center, valsM2023, align='center', height=bin_size, color='b', alpha=0.5)
    ax2.barh(bins_center, valsF2023, align='center', height=bin_size, color='r', alpha=0.5)
    #fig.title("AGAP 2023 Population pyramid")
    # Add axis labels and title
    ax1.set_xlabel('Hommes')
    ax1.set_ylabel('Age')
    #ax1.set_title('Age Pyramid - Males')
    ax2.set_xlabel('Femmes')
    #ax2.set_title('Age Pyramid - Females')



    # Add valsM and valsF as lines superimposed over the bar charts, but with the style of a barplot
    ax1.barh(bins_center, valsMnext, align='center', height=5, edgecolor='b',color='None',fill='False',linestyle='--')
    ax2.barh(bins_center, valsFnext,align='center', height=5,edgecolor='r',color='None', fill='False',linestyle='--')


    # Add gridlines and adjust subplot spacing
    ax1.grid(True, axis='x', linestyle='--', alpha=0.5)
    ax2.grid(True, axis='x', linestyle='--', alpha=0.5)
    fig.tight_layout()
    plt.show()
#    plt.savefig('population_pyramid.png')



nb_teamates=300
data=generate_csv_file(nb_teamates,"/home/rfernandez/Bureau/test.csv")
