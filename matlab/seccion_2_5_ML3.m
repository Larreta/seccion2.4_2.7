% 2.5-ML3 Comprobar columnas con sum
As={[2/3 1/3 1/2; 1/3 1/3 1/4; 0 1/3 1/4], [1/2 3/5 7/10; 3/10 1/5 3/10; 1/10 1/5 0], [33/50 1/4 1/8; 33/100 1/4 5/8; 0 1/2 1/4]};
for k=1:numel(As)
 T=As{k}; disp(sum(T,1)); disp(all(T(:)>=0) && all(abs(sum(T,1)-1)<1e-12));
end
