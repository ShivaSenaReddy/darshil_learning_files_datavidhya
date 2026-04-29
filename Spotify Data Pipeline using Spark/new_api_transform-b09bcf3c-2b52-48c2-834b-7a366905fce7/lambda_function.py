import json
import boto3
import pandas as pd
import csv
from io import StringIO
from datetime import datetime
def news_article_list(top_headlines):
    news=[]
    for top_headline in top_headlines:
        for article in top_headline['articles']:
            source_name=article['source']['name']
            author=article['author']
            title=article['title']
            description=article['description']
            published_at=article['publishedAt']
            news_article={'source_name':source_name,'author':author,'title':title,'description':description,
                        'published_at':published_at}
            news.append(news_article)
    return news

    
def lambda_handler(event, context):
    s3=boto3.client('s3')
    bucket='news-bucket-jssr'
    # print(s3.list_objects(Bucket=bucket,Prefix='raw_data/to_processed/'))
    contents=s3.list_objects(Bucket=bucket,Prefix='raw_data/to_processed/')['Contents']
    top_headlines=[]
    news_list=[]
    news_keys=[]
    for file in contents:
        if(file['Key'].endswith('json')):
            response=s3.get_object(Bucket=bucket,Key=file['Key'])
            contents=response['Body'].read()
            json_object=json.loads(contents)  
            top_headlines.append(json_object)
            news_keys.append(file['Key'])
    # print(type((top_headlines)))
    # print(top_headlines)
    news_list=news_article_list(top_headlines)
    # print(news_list) 
    news_df=pd.DataFrame.from_dict(news_list)
    csv_buffer=StringIO()
    news_df.to_csv(csv_buffer,index=False,quoting=csv.QUOTE_ALL)
    news_content=csv_buffer.getvalue()
    s3.put_object(Bucket=bucket,Key='transformed_data/news_data/news_'+str(datetime.now())+'.csv',
    Body=news_content)

    # news_list=news_article_list(top_headlines)     
    # print(news_list)
    s3_resource=boto3.client('s3')
    # print(news_keys[0])
    for key in news_keys:
        try:
            s3_resource.copy_object(Bucket=bucket,
            CopySource={"Bucket":bucket,"Key":key},
            Key='raw_data/processed/'+key.split('/')[-1])
            s3_resource.delete_object(Bucket=bucket,Key=key)
        except Exception as e:
            print(e)

                    
       
        
       



        

        



