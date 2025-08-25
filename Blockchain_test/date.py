from datatime import datatime 

datetome_str= 'apr 22 2020 9:28PM'

datatime_obj = datatime.striptime(datatime_str, '%b %d %Y %I: %M%p' )