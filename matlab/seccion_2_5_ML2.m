% 2.5-ML2 Estados con MATLAB · ejemplo 4
T=[1/2 3/5 2/5; 1/4 3/10 3/10; 1/4 1/10 3/10];
x=[1/10; 3/10; 3/5];
for k=1:5
 y=T^k*x; fprintf("k=%d\n",k); disp(y); assert(abs(sum(y)-1)<1e-12);
end
