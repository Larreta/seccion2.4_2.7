% 2.5-ML1 Estados con MATLAB · ejemplo 3
T=[67/100 1/2; 33/100 1/2];
x=[1; 0];
for k=1:5
 y=T^k*x; fprintf("k=%d\n",k); disp(y); assert(abs(sum(y)-1)<1e-12);
end
