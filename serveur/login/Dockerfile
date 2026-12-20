FROM amazoncorretto:25-alpine

COPY ./build/libs/login.jar /app/login.jar
COPY docker.config.properties /app/login.config.properties

WORKDIR /app

CMD ["java", "-XX:MaxRAMPercentage=75", "-XX:+UseCompactObjectHeaders", "-jar", "login.jar"]